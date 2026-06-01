# Model Card for the BBO Optimisation Workflow

## 1. Model Overview

- Model name: `Hybrid Trust-Region Bayesian Optimisation Workflow`
- Version: `vFinal` public documentation snapshot
- Developer: Tom Reynolds
- Type: surrogate-assisted sequential black-box optimisation policy
- Primary task: maximise eight unknown continuous black-box functions under a one-query-per-function-per-round budget
- Repository licence: public for coursework, peer review and portfolio inspection; see `LICENSE`

This is not a single static model deployed once and left unchanged. It is an iterative optimisation workflow that refits surrogates after each round, chooses one new candidate per function, records the decision logic and updates itself when fresh evaluations arrive.

## 2. Intended Use

The workflow is intended for:

- low-budget sequential optimisation of continuous black-box objectives;
- inspection by course assessors, peers and portfolio reviewers;
- demonstrating a transparent Bayesian optimisation workflow with traceable decisions.

It is not recommended for:

- one-shot optimisation without sequential feedback;
- categorical, combinatorial or heavily constrained search spaces without redesign;
- very high-dimensional problems where the current surrogate settings would be too weak;
- high-stakes real-world decisions without additional validation and human review.

## 3. Data Used by the Approach

The optimiser fits its surrogates using the capstone optimisation history itself.

- Data source: cumulative query-and-evaluation history stored in `initial_data/` and `deliverables/submissions/`.
- Final evaluated snapshot: `279` observations across the eight functions.
- Input modality: continuous numeric vectors.
- Output modality: one scalar objective value per function.
- Preprocessing: append-only ingestion, duplicate checks, portal-string parsing and internal model-specific scaling where needed.

The stored optimisation data remains close to raw portal inputs and outputs. Derived scaling and model-specific preprocessing happen inside the fitting code rather than overwriting the source arrays.

## 4. Strategy Details

### Core Modelling Stack

The later workflow used:

- Gaussian Process regression for predictive mean and uncertainty;
- MLP regression for non-linear local structure;
- logistic regression and RBF SVM classifiers to separate stronger and weaker response regions;
- UCB and EI acquisition functions to manage exploration versus exploitation;
- novelty and duplicate checks to avoid low-value repeats;
- boundary checks and selective boundary relaxation;
- local trust-region models around stronger basins;
- clustering and PCA diagnostics for final-round reasoning.

### Round-by-Round Evolution

- Round 1: broad exploration using random and Latin-hypercube-style candidates with a max-distance rule.
- Rounds 2-3: GP-guided Bayesian optimisation with Matern kernels, randomised tuning and EI/UCB switching.
- Rounds 4-5: exploration-heavy hybrid stack with UCB, novelty floors, MLP regression and logistic/SVM region checks.
- Rounds 6-8: controlled exploitation with lower UCB pressure and selective EI.
- Rounds 9-12: trust-region hybrid search with adaptive GP-versus-MLP weighting, cluster diagnostics and PCA diagnostics.
- Round 13: final exploit policy, anchor refinements around known basins and one evidence-led Function 5 out-of-hypercube probe.

### Decision Transparency

Each round records:

- the chosen acquisition type;
- validation metrics for GP and MLP surrogates;
- adaptive model weights;
- novelty and duplicate checks;
- boundary distances and manual overrides;
- the final submitted candidate written to debug JSON.

This means the repository shows not only the final answer, but also why each answer was chosen.

## 5. Performance

Because the eight functions operate on different numeric scales, I used both raw per-function outputs and rank-based whole-round summaries.

| Function | Best submitted value | Best submitted round | Final round output | Final round rank |
| --- | ---: | ---: | ---: | ---: |
| f1 | `8.756477e-11` | 13 | `8.756477e-11` | 1 |
| f2 | `0.648889` | 6 | `0.497721` | 8 |
| f3 | `-0.026754` | 9 | `-0.041988` | 2 |
| f4 | `0.511953` | 12 | `0.511918` | 2 |
| f5 | `236959482.082500` | 13 | `236959482.082500` | 1 |
| f6 | `-0.232668` | 13 | `-0.232668` | 1 |
| f7 | `2.337469` | 13 | `2.337469` | 1 |
| f8 | `9.954251` | 7 | `9.953610` | 2 |

The final round had the best average submitted rank: `2.25`. The raw total is dominated by Function 5 because the final out-of-hypercube point produced a very large jump, so the rank view is the more balanced measure of whole-round quality.

## 6. Assumptions and Limitations

The workflow assumes:

- local smoothness is strong enough that nearby points provide useful guidance;
- surrogate validation quality is informative enough to decide how much trust to place in GP versus MLP models;
- one new observation per round still contains enough signal to justify targeted refinement;
- boundary behaviour in Function 5 reflected a real improving direction rather than pure noise.

Important limitations are:

- the evaluation budget was extremely small;
- several thresholds are heuristic rather than theoretically optimal;
- weak-signal functions can tempt over-interpretation of noise;
- strong local basins can cause premature over-exploitation;
- the final Function 5 move was evidence-led, but it also depended on peer/class information beyond the local surrogate.

## 7. Ethical and Interpretability Considerations

This workflow does not use personal data, so demographic fairness is not the central risk. The main risk is epistemic overconfidence: presenting local improvements as if the hidden functions had been fully identified.

The repository mitigates that by preserving:

- raw and derived data artefacts;
- debug JSON for candidate decisions;
- model-card and datasheet documentation;
- work logs and reflections that explain uncertainty, failed moves and manual overrides.

## 8. Life Cycle

- Final update scope: completed BBO capstone through Round 13.
- Monitoring plan: no further optimisation rounds are planned; future updates should be limited to documentation corrections or repository-publication housekeeping.
