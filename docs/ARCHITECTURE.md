# Software Architecture

## Design Goals

- Keep optimisation decisions reproducible and auditable.
- Separate data, model logic, submissions, results and narrative documentation.
- Preserve the full round history rather than overwriting earlier decisions.
- Make the final public repository understandable to both technical and non-technical reviewers.

## High-Level Pipeline

1. Load current data for each function from `initial_data/function_*/`.
2. Fit per-function surrogate models and supporting diagnostics.
3. Generate candidate pools from global samples, local perturbations and trust-region neighbourhoods.
4. Score candidates with acquisition logic, model predictions, classification cues, novelty and boundary checks.
5. Select one candidate vector per function.
6. Write portal-ready strings and debug JSON.
7. Ingest returned outputs when available and append them into the cumulative arrays.
8. Document the decision and outcome in a work log or reflection.

## Component Map

### Data Layer

- `initial_data/function_*/initial_inputs.npy`
- `initial_data/function_*/initial_outputs.npy`
- `initial_data/function_*/initial_*_round00.npy`
- `results/round_output_history.csv`
- `results/final_best_by_function.csv`

### Modelling and Orchestration Layer

- `execution/bo_core.py`: shared optimisation core for parsing, ingestion, GP fitting, MLP fitting, classifier fitting, acquisition scoring, refinement and artefact writing.
- `execution/propose_round_XX_candidates.py`: round-specific wrappers that set strategy defaults and preserve the exact policy used at that point.
- `execution/propose_round_13_candidates.py`: final-round wrapper with exploit defaults, anchor refinements and the Function 5 final override.

### Artefact Layer

- `deliverables/submissions/round_XX_inputs.txt`
- `deliverables/submissions/round_XX_portal_strings.txt`
- `deliverables/submissions/round_XX_portal_strings.json`
- `deliverables/submissions/round_XX_outputs.txt`
- `deliverables/submissions/round_XX_hybrid_debug.json`
- `figures/*.png`

### Documentation Layer

- `README.md`
- `docs/DATASET_DATASHEET.md`
- `docs/MODEL_CARD.md`
- `docs/REPRODUCIBILITY.md`
- `docs/RESULTS_SUMMARY.md`
- `deliverables/notes/round_XX_work_log.md`
- `deliverables/reflections/*.md`
- `notebooks/final_method_and_results.ipynb`

## Modelling Stack

- Gaussian Process Regressor:
  - Provides predictive mean and uncertainty for acquisition scoring.
  - Uses Matern-style kernels and validation diagnostics.
- MLP Regressor:
  - Adds a flexible non-linear surrogate for shortlist reranking.
- Logistic Regression and RBF SVM:
  - Classify high-versus-low response regions and highlight boundary uncertainty.
- Acquisition Functions:
  - UCB for uncertainty-aware exploration.
  - EI for local exploitation when incumbents are convincing.
- Trust Regions:
  - Local models around strong observed basins, used heavily from Round 9 onwards.

## Strategy Policy

The final policy was evidence-led rather than fixed:

- early rounds favoured exploration and novelty;
- middle rounds introduced GP/MLP/classifier hybrid scoring;
- later rounds used trust-region refinement and adaptive model weights;
- the final round mostly exploited proven basins, with one deliberate high-risk Function 5 boundary break.

## Trade-Offs

Benefits:

- better uncertainty handling than pure random search;
- better local sample efficiency than one global surrogate;
- clear audit trail through debug JSON and work logs;
- flexible enough to treat each function differently.

Costs:

- more moving parts than a simple GP baseline;
- heuristic thresholds in a small-data setting;
- manual judgement was still needed where model evidence and observed results diverged.
