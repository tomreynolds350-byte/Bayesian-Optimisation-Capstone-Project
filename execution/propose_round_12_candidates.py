from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import numpy as np

from bo_core import (
    append_round_to_initial_data,
    build_round_candidate_parser,
    choose_hybrid_candidate,
    parse_latest_round,
    save_round_outputs_snapshot,
    write_submission_outputs,
)


def _record_submitted_candidate(
    x: np.ndarray,
    candidate: np.ndarray,
    info: Dict[str, Any],
    low: float,
    high: float,
) -> None:
    candidate_arr = np.asarray(candidate, dtype=float).reshape(-1)
    info["submitted_candidate"] = [float(v) for v in candidate_arr.tolist()]
    info["submitted_candidate_portal_key"] = "-".join(f"{float(v):.6f}" for v in candidate_arr)
    info["submitted_candidate_min_dist"] = float(np.min(np.linalg.norm(x - candidate_arr, axis=1)))
    info["submitted_candidate_bound_dist"] = float(
        min(np.min(candidate_arr - float(low)), np.min(float(high) - candidate_arr))
    )
    existing_portal_keys = {"-".join(f"{float(v):.6f}" for v in row) for row in np.asarray(x, dtype=float)}
    info["submitted_candidate_matches_existing_portal"] = (
        info["submitted_candidate_portal_key"] in existing_portal_keys
    )


def _add_cluster_diagnostics(x: np.ndarray, y: np.ndarray, candidate: np.ndarray, info: Dict[str, Any]) -> None:
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float).reshape(-1)
    candidate_arr = np.asarray(candidate, dtype=float).reshape(-1)

    top_k = min(3, len(y_arr))
    top_idx = np.argsort(y_arr)[::-1][:top_k]
    top_points = x_arr[top_idx]
    top_centroid = np.mean(top_points, axis=0)
    top_radii = np.linalg.norm(top_points - top_centroid, axis=1)
    best_point = x_arr[int(top_idx[0])]

    recent_k = min(3, len(y_arr))
    recent_points = x_arr[-recent_k:]
    recent_outputs = y_arr[-recent_k:]
    recent_centroid = np.mean(recent_points, axis=0)
    recent_radii = np.linalg.norm(recent_points - recent_centroid, axis=1)

    dist_to_top_centroid = float(np.linalg.norm(candidate_arr - top_centroid))
    top_max_radius = float(np.max(top_radii)) if top_radii.size else 0.0
    if dist_to_top_centroid <= top_max_radius:
        cue = "inside_top_cluster"
    elif dist_to_top_centroid <= top_max_radius + max(float(np.mean(top_radii)), 0.05):
        cue = "top_cluster_boundary"
    else:
        cue = "separate_or_exploratory_cluster"

    info["cluster_top_k"] = int(top_k)
    info["cluster_top_indices"] = [int(i) for i in top_idx.tolist()]
    info["cluster_top_outputs"] = [float(y_arr[i]) for i in top_idx.tolist()]
    info["cluster_top_centroid"] = [float(v) for v in top_centroid.tolist()]
    info["cluster_top_mean_radius"] = float(np.mean(top_radii)) if top_radii.size else 0.0
    info["cluster_top_max_radius"] = top_max_radius
    info["cluster_submitted_dist_to_top_centroid"] = dist_to_top_centroid
    info["cluster_submitted_min_dist_to_top_point"] = float(np.min(np.linalg.norm(top_points - candidate_arr, axis=1)))
    info["cluster_submitted_dist_to_best_point"] = float(np.linalg.norm(candidate_arr - best_point))
    info["cluster_distance_cue"] = cue
    info["cluster_recent_k"] = int(recent_k)
    info["cluster_recent_outputs"] = [float(v) for v in recent_outputs.tolist()]
    info["cluster_recent_centroid"] = [float(v) for v in recent_centroid.tolist()]
    info["cluster_recent_mean_radius"] = float(np.mean(recent_radii)) if recent_radii.size else 0.0
    info["cluster_recent_max_radius"] = float(np.max(recent_radii)) if recent_radii.size else 0.0
    info["cluster_submitted_dist_to_recent_centroid"] = float(np.linalg.norm(candidate_arr - recent_centroid))


def _add_pca_diagnostics(x: np.ndarray, y: np.ndarray, candidate: np.ndarray, info: Dict[str, Any]) -> None:
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float).reshape(-1)
    candidate_arr = np.asarray(candidate, dtype=float).reshape(-1)

    x_mean = np.mean(x_arr, axis=0)
    x_std = np.std(x_arr, axis=0)
    x_std = np.where(x_std < 1e-12, 1.0, x_std)
    x_scaled = (x_arr - x_mean) / x_std
    candidate_scaled = (candidate_arr - x_mean) / x_std

    _, singular_values, components = np.linalg.svd(x_scaled, full_matrices=False)
    eigenvalues = np.square(singular_values) / max(len(x_arr) - 1, 1)
    total_variance = float(np.sum(eigenvalues))
    explained = eigenvalues / total_variance if total_variance > 0 else np.zeros_like(eigenvalues)
    cumulative = np.cumsum(explained)
    retain_80 = int(np.searchsorted(cumulative, 0.80) + 1) if cumulative.size else 0
    retain_90 = int(np.searchsorted(cumulative, 0.90) + 1) if cumulative.size else 0

    scores = x_scaled @ components.T
    candidate_scores = candidate_scaled @ components.T
    max_pc = min(3, scores.shape[1])
    pc_y_corr: List[float] = []
    for pc_idx in range(max_pc):
        pc_values = scores[:, pc_idx]
        if float(np.std(pc_values)) < 1e-12 or float(np.std(y_arr)) < 1e-12:
            pc_y_corr.append(0.0)
        else:
            pc_y_corr.append(float(np.corrcoef(pc_values, y_arr)[0, 1]))

    top_k = min(3, len(y_arr))
    top_idx = np.argsort(y_arr)[::-1][:top_k]
    pca_top_centroid = np.mean(scores[top_idx, :max_pc], axis=0) if max_pc else np.array([])
    pca_candidate_scores = candidate_scores[:max_pc]

    loading_summary: Dict[str, List[Dict[str, float]]] = {}
    for pc_idx in range(min(2, components.shape[0])):
        order = np.argsort(np.abs(components[pc_idx]))[::-1][: min(3, components.shape[1])]
        loading_summary[f"pc{pc_idx + 1}"] = [
            {"dimension_1_based": int(dim_idx + 1), "loading": float(components[pc_idx, dim_idx])}
            for dim_idx in order
        ]

    info["pca_explained_variance_ratio"] = [float(v) for v in explained.tolist()]
    info["pca_cumulative_variance_ratio"] = [float(v) for v in cumulative.tolist()]
    info["pca_components_to_retain_80pct"] = retain_80
    info["pca_components_to_retain_90pct"] = retain_90
    info["pca_top_loadings"] = loading_summary
    info["pca_pc_y_correlations_first3"] = pc_y_corr
    info["pca_submitted_scores_first3"] = [float(v) for v in pca_candidate_scores.tolist()]
    info["pca_top_cluster_centroid_scores_first3"] = [float(v) for v in pca_top_centroid.tolist()]
    info["pca_submitted_dist_to_top_cluster_first3"] = (
        float(np.linalg.norm(pca_candidate_scores - pca_top_centroid)) if max_pc else 0.0
    )


def _maybe_apply_f5_boundary_probe(
    func_id: int,
    x: np.ndarray,
    y: np.ndarray,
    candidate: np.ndarray,
    info: Dict[str, Any],
    low: float,
    high: float,
) -> np.ndarray:
    if func_id != 5:
        return candidate

    top_idx = np.argsort(y)[::-1][:2]
    top_points = np.asarray(x[top_idx], dtype=float)
    if top_points.shape[0] < 2:
        return candidate
    if not np.all(top_points >= 0.97):
        return candidate

    anchor = np.mean(top_points, axis=0)
    if bool(info.get("boundary_policy_relaxed_high", False)):
        probe_step = min(0.010, max(0.004, 0.5 * max(float(high) - float(np.max(anchor)), 0.0)))
        override = np.clip(np.maximum(anchor + probe_step, np.max(top_points, axis=0)), low, high)
        info["manual_boundary_probe_used"] = True
        info["manual_boundary_probe_reason"] = (
            "Top f5 observations still sit in the upper-boundary corner, so Round 12 performs a controlled "
            "outward probe above the old 0.98 ceiling."
        )
        info["model_candidate_before_probe"] = [float(v) for v in np.asarray(candidate, dtype=float).tolist()]
        info["boundary_probe_candidate"] = [float(v) for v in override.tolist()]
        info["boundary_probe_anchor_vectors"] = [[float(v) for v in row.tolist()] for row in top_points]
        info["boundary_probe_step"] = float(probe_step)
        return override

    if np.any(np.asarray(candidate, dtype=float) < 0.95):
        override = np.clip(anchor, low, high)
        info["manual_corner_override_used"] = True
        info["manual_corner_override_reason"] = (
            "Top f5 observations occupy the same high corner basin, but the model candidate exited that basin."
        )
        info["model_candidate_before_override"] = [float(v) for v in np.asarray(candidate, dtype=float).tolist()]
        info["override_candidate"] = [float(v) for v in override.tolist()]
        return override

    return candidate


def main() -> None:
    parser = build_round_candidate_parser(
        description="Ingest latest round outputs and propose Round 12 candidates (PCA-diagnostic trust-region hybrid).",
        inputs_default=Path(r"c:\Users\tom_m\Downloads\inputs.txt"),
        outputs_default=Path(r"c:\Users\tom_m\Downloads\outputs.txt"),
        seed_default=20260429,
        prefix_default="round_12",
    )
    parser.set_defaults(
        strategy="exploit",
        kappa=1.20,
        z_best_threshold=1.55,
        boundary_margin=0.03,
        allow_boundary_relaxation=True,
    )
    args = parser.parse_args()

    parsed = parse_latest_round(args.inputs_path, args.outputs_path, args.round_index)
    if args.skip_ingest:
        ingest_summary = {"skipped": True}
    else:
        ingest_summary = append_round_to_initial_data(
            data_root=args.data_root,
            round_inputs=parsed.round_inputs,
            round_outputs=parsed.round_outputs,
        )
        save_round_outputs_snapshot(parsed.round_outputs, args.out_dir, "round_11_outputs_canonical.txt")

    rng = np.random.default_rng(args.seed)
    raw_vectors: Dict[str, List[float]] = {}
    portal_strings: Dict[str, str] = {}
    debug_info: Dict[str, Dict[str, Any]] = {
        "_ingest_summary": ingest_summary,
        "_config": {
            "seed": args.seed,
            "low": args.low,
            "high": args.high,
            "boundary_margin": args.boundary_margin,
            "round_index": args.round_index,
            "inputs_path": str(args.inputs_path),
            "outputs_path": str(args.outputs_path),
            "strategy": args.strategy,
            "kappa": args.kappa,
            "z_best_threshold": args.z_best_threshold,
            "prefix": args.prefix,
            "skip_ingest": bool(args.skip_ingest),
            "allow_boundary_relaxation": bool(args.allow_boundary_relaxation),
            "cluster_diagnostics": "top-3 centroid/radius and recent-3 centroid/radius recorded per function",
            "pca_diagnostics": "standardized-input PCA explained variance, loadings, and candidate PC scores recorded per function",
        },
    }

    for func_id in range(1, 9):
        func_key = f"function_{func_id}"
        x = np.load(args.data_root / func_key / "initial_inputs.npy")
        y = np.load(args.data_root / func_key / "initial_outputs.npy").reshape(-1)
        candidate, info = choose_hybrid_candidate(
            x=x,
            y=y,
            rng=rng,
            low=args.low,
            high=args.high,
            boundary_margin=args.boundary_margin,
            seed=args.seed + func_id * 17,
            strategy=args.strategy,
            kappa=args.kappa,
            z_best_threshold=args.z_best_threshold,
            allow_boundary_relaxation=bool(args.allow_boundary_relaxation),
        )
        effective_low = float(info.get("effective_low", args.low))
        effective_high = float(info.get("effective_high", args.high))
        candidate = _maybe_apply_f5_boundary_probe(
            func_id=func_id,
            x=x,
            y=y,
            candidate=np.asarray(candidate, dtype=float),
            info=info,
            low=effective_low,
            high=effective_high,
        )
        _record_submitted_candidate(
            x=x,
            candidate=candidate,
            info=info,
            low=effective_low,
            high=effective_high,
        )
        _add_cluster_diagnostics(x=x, y=y, candidate=np.asarray(candidate, dtype=float), info=info)
        _add_pca_diagnostics(x=x, y=y, candidate=np.asarray(candidate, dtype=float), info=info)
        raw_vectors[func_key] = [float(v) for v in np.asarray(candidate, dtype=float).tolist()]
        portal_strings[func_key] = "-".join(f"{float(v):.6f}" for v in np.asarray(candidate, dtype=float))
        debug_info[func_key] = info

    write_submission_outputs(
        args.out_dir,
        raw_vectors,
        portal_strings,
        debug_info,
        prefix=args.prefix,
        debug_label="hybrid_debug",
    )


if __name__ == "__main__":
    main()
