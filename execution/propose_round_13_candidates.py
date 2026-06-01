from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import numpy as np

from bo_core import (
    append_round_to_initial_data,
    build_round_candidate_parser,
    choose_hybrid_candidate,
    parse_batch_file,
    parse_latest_round,
    save_round_outputs_snapshot,
    write_submission_outputs,
)
from propose_round_12_candidates import (
    _add_cluster_diagnostics,
    _add_pca_diagnostics,
    _record_submitted_candidate,
)


FINAL_ANCHOR_PROBES: Dict[int, np.ndarray] = {
    1: np.array([0.3710, 0.5262], dtype=float),
    2: np.array([0.6952, 0.8964], dtype=float),
    4: np.array([0.4040, 0.4130, 0.3900, 0.4263], dtype=float),
    5: np.array([3.5, 3.5, 3.5, 3.5], dtype=float),
    6: np.array([0.4700, 0.4200, 0.7550, 0.8000, 0.1300], dtype=float),
}


def _compute_submitted_round_stats(outputs_path: Path) -> Dict[str, Any]:
    output_batches = parse_batch_file(outputs_path)
    outputs = np.asarray([[float(v) for v in row] for row in output_batches], dtype=float)
    if outputs.ndim != 2 or outputs.shape[1] != 8:
        raise ValueError(f"Expected submitted outputs with shape (n_rounds, 8), got {outputs.shape}")

    latest = outputs[-1]
    previous = outputs[-2] if outputs.shape[0] >= 2 else np.full(8, np.nan)
    round_1 = outputs[0]
    best_values = np.max(outputs, axis=0)
    best_rounds = np.argmax(outputs, axis=0) + 1

    latest_ranks: List[int] = []
    round_avg_ranks: List[float] = []
    for round_idx in range(outputs.shape[0]):
        row_ranks: List[int] = []
        for func_idx in range(outputs.shape[1]):
            order = np.argsort(outputs[:, func_idx])[::-1]
            rank = int(np.where(order == round_idx)[0][0] + 1)
            row_ranks.append(rank)
            if round_idx == outputs.shape[0] - 1:
                latest_ranks.append(rank)
        round_avg_ranks.append(float(np.mean(row_ranks)))

    best_tol = np.maximum(1e-15, 1e-12 * np.maximum(1.0, np.abs(best_values)))

    return {
        "n_submitted_rounds": int(outputs.shape[0]),
        "latest_round": int(outputs.shape[0]),
        "latest_outputs": [float(v) for v in latest.tolist()],
        "delta_vs_previous_round": [float(v) for v in (latest - previous).tolist()],
        "improved_vs_previous_round_count": int(np.sum(latest > previous)),
        "improved_vs_round_1_count": int(np.sum(latest > round_1)),
        "submitted_best_values": [float(v) for v in best_values.tolist()],
        "submitted_best_rounds": [int(v) for v in best_rounds.tolist()],
        "latest_is_submitted_best": [bool(v) for v in (latest >= best_values - best_tol).tolist()],
        "latest_ranks_by_function": latest_ranks,
        "latest_average_submitted_rank": float(np.mean(latest_ranks)),
        "latest_median_submitted_rank": float(np.median(latest_ranks)),
        "best_average_rank_round": int(np.argmin(round_avg_ranks) + 1),
        "best_average_rank": float(np.min(round_avg_ranks)),
        "rounds_holding_submitted_bests_count": [
            int(np.sum(np.argmax(outputs, axis=0) == round_idx)) for round_idx in range(outputs.shape[0])
        ],
    }


def _apply_final_manual_policy(
    func_id: int,
    candidate: np.ndarray,
    info: Dict[str, Any],
) -> np.ndarray:
    if func_id not in FINAL_ANCHOR_PROBES:
        info["final_candidate_source"] = "trust_region_hybrid"
        return candidate

    override = FINAL_ANCHOR_PROBES[func_id].copy()
    info["final_manual_override_used"] = True
    info["model_candidate_before_final_override"] = [
        float(v) for v in np.asarray(candidate, dtype=float).reshape(-1).tolist()
    ]
    info["final_manual_override_candidate"] = [float(v) for v in override.tolist()]

    if func_id == 5:
        info["final_candidate_source"] = "external_whatsapp_f5_out_of_hypercube_probe"
        info["final_manual_override_reason"] = (
            "Final-round external class-group evidence says f5 accepts out-of-hypercube values and that the "
            "high-yield region lies between 3.0 and 4.0. The submitted point uses the centre of that interval "
            "in all four f5 coordinates."
        )
        info["final_manual_override_bounds_interpreted"] = {"low": 3.0, "high": 4.0}
    else:
        info["final_candidate_source"] = "final_anchor_refinement"
        info["final_manual_override_reason"] = (
            "The final round has no follow-up feedback step, so this function uses a small non-duplicate "
            "refinement around the strongest known observed basin instead of a wider model drift."
        )

    return override


def main() -> None:
    parser = build_round_candidate_parser(
        description="Ingest Round 12 outputs and propose final Round 13 candidates.",
        inputs_default=Path(r"c:\Users\tom_m\Downloads\inputs.txt"),
        outputs_default=Path(r"c:\Users\tom_m\Downloads\outputs.txt"),
        seed_default=20260504,
        prefix_default="round_13",
    )
    parser.set_defaults(
        strategy="exploit",
        kappa=1.15,
        z_best_threshold=1.50,
        boundary_margin=0.03,
        allow_boundary_relaxation=True,
    )
    args = parser.parse_args()

    parsed = parse_latest_round(args.inputs_path, args.outputs_path, args.round_index)
    submitted_round_stats = _compute_submitted_round_stats(args.outputs_path)
    if args.skip_ingest:
        ingest_summary = {"skipped": True}
    else:
        ingest_summary = append_round_to_initial_data(
            data_root=args.data_root,
            round_inputs=parsed.round_inputs,
            round_outputs=parsed.round_outputs,
        )
        save_round_outputs_snapshot(parsed.round_outputs, args.out_dir, "round_12_outputs_canonical.txt")

    rng = np.random.default_rng(args.seed)
    raw_vectors: Dict[str, List[float]] = {}
    portal_strings: Dict[str, str] = {}
    debug_info: Dict[str, Dict[str, Any]] = {
        "_ingest_summary": ingest_summary,
        "_submitted_round_stats": submitted_round_stats,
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
            "final_round_policy": "normal bounded trust-region hybrid except f5 external out-of-hypercube probe",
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
        candidate = _apply_final_manual_policy(
            func_id=func_id,
            candidate=np.asarray(candidate, dtype=float),
            info=info,
        )
        effective_low = float(info.get("effective_low", args.low))
        effective_high = float(info.get("effective_high", args.high))
        if func_id == 5:
            effective_low = 3.0
            effective_high = 4.0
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
