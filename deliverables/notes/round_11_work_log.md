# Round 11 Work Log (ML Student Notes)

## Why this document exists
You asked me to continue the BBO capstone in the same style as prior weeks, using the new Round 10 outputs to assess progress and prepare the Round 11 submission. This week also required an explicit clustering lens: local groupings, centroid and distance cues, and how those patterns informed the next query choices.

## 1) Round 10 ingestion from local submission artifacts
What I used:
- `deliverables/submissions/round_10_inputs_batched.txt`
- `deliverables/submissions/round_10_outputs.txt`

What was done:
- Created the Round 10 batched input helper by appending the submitted Round 10 input batch to the existing Round 9 batched input history.
- Parsed the latest batch from the Round 10 outputs file.
- Appended the Round 10 `(x, y)` pair into each function's `initial_data/function_*/` arrays.
- Wrote the canonical Round 10 output snapshot to `deliverables/submissions/round_10_outputs_canonical.txt`.

Current sample counts after Round 10 ingestion:
- f1: 20
- f2: 20
- f3: 25
- f4: 40
- f5: 30
- f6: 30
- f7: 40
- f8: 50

## 2) Round 10 outcomes and challenge stats
Observed change (`round_10_output - round_09_output`):
- f1: up by `+8.73e-11`
- f2: down by `-0.0817`
- f3: down by `-0.0394`
- f4: down by `-4.5996`
- f5: up by `+181.9179`
- f6: up by `+0.0728`
- f7: up by `+0.0574`
- f8: down by `-0.0295`

Objective impact (maximize each function):
- `4/8` improved vs Round 9.
- `8/8` improved vs the Round 1 baseline.
- Round 10 average submitted-round rank: `2.875` with median rank `2.0`.
- Round 10 currently holds the best submitted result in `4/8` functions:
  - f1, f5, f6, f7
- Round 10 also set new all-time bests (initial data + submitted rounds) in the same `4/8` functions:
  - f1, f5, f6, f7

Current best submitted-round source:
- f1: Round 10
- f2: Round 6
- f3: Round 9
- f4: Round 7
- f5: Round 10
- f6: Round 10
- f7: Round 10
- f8: Round 7

Current all-time best source:
- f1: Round 10
- f2: Round 6
- f3: Round 9
- f4: Round 7
- f5: Round 10
- f6: Round 10
- f7: Round 10
- f8: Round 7

Interpretation:
- Round 10 was not as broad as Round 9, but it was still high value because it moved four functions to new all-time bests.
- The strongest current evidence sits in f5, f6, and f7, where recent local refinement is still producing gains.
- The main recovery targets are f2, f3, f4, and f8, where the best source is older than Round 10.

## 3) Module 22 clustering lens and code review
The Module 22 material emphasised:
- clustering as grouping by similarity or distance,
- Euclidean, centroid, minimum, maximum, and average distance cues,
- k-means-style centroid updates,
- hierarchical clustering's interpretability and myopic risk,
- and practical caution around noise, outliers, scaling, and stability.

Code review outcome:
- I kept the core `bo_core.py` optimiser intact because the existing trust-region hybrid already uses local high-performing neighbourhoods, novelty distance, boundary distance, and GP/NN/classifier evidence.
- I added a scoped Round 11 wrapper, `execution/propose_round_11_candidates.py`, with cluster diagnostics in the debug JSON.
- The new diagnostics record each function's top-3 centroid/radius, recent-3 centroid/radius, submitted distance to the top centroid, submitted distance to the best point, and a short distance cue (`inside_top_cluster`, `top_cluster_boundary`, or `separate_or_exploratory_cluster`).
- This improves explanation and auditability without changing the core surrogate scoring logic.

## 4) Round 11 strategy summary
Round 11 keeps the trust-region hybrid and uses the new cluster diagnostics to describe why each point was chosen:
- f1: UCB, inside the loose top cluster. Round 10 became the best observed f1 value, but the signal remains numerically tiny, so the point stays exploratory rather than over-claiming a stable optimum.
- f2: UCB, inside a broad high-performing cluster near the older f2 basin. The point is close to recent high-value territory because Round 10 underperformed and Round 6 still holds the best.
- f3: UCB, separate/exploratory cluster. Round 10's high-high-low variant worsened relative to Round 9, so this round probes a distinct high-`x1`, low-`x2` region instead of further tightening the same local group.
- f4: EI, inside the tight top cluster. The top cluster radius is small, so this is a centroid-tightening move around the old Round 7/Round 3 basin.
- f5: EI plus manual boundary probe. The top observations form a clear all-high upper-corner cluster, so the new query tightens just outside the latest boundary point.
- f6: UCB, top-cluster boundary. Round 10 improved the all-time best, but `z_best` remains just below the EI threshold, so this stays a cautious boundary probe along the improving ridge.
- f7: EI, top-cluster boundary. The recent f7 cluster has repeatedly improved, so this is a local boundary refinement rather than a reset.
- f8: EI, top-cluster boundary. Round 10 was near but below the Round 7/Round 8/Round 9 cluster, so the query stays in that family while avoiding an exact duplicate.

## 5) Official Round 11 query set prepared
Canonical portal strings (`deliverables/submissions/round_11_portal_strings.txt`):
- function_1: `0.527443-0.907945`
- function_2: `0.696035-0.902656`
- function_3: `0.942764-0.085643-0.315435`
- function_4: `0.380084-0.430257-0.393729-0.410742`
- function_5: `0.994658-0.994522-0.994745-0.994820`
- function_6: `0.443891-0.387688-0.755835-0.886502-0.236217`
- function_7: `0.047706-0.293709-0.149861-0.214726-0.318875-0.691485`
- function_8: `0.095630-0.046231-0.094464-0.031671-0.840340-0.745142-0.198096-0.640544`

## 6) Artifacts created/updated
- New execution wrapper:
  - `execution/propose_round_11_candidates.py`
- New Round 10 helper/snapshot:
  - `deliverables/submissions/round_10_inputs_batched.txt`
  - `deliverables/submissions/round_10_outputs_canonical.txt`
- Round 11 canonical files:
  - `deliverables/submissions/round_11_inputs.txt`
  - `deliverables/submissions/round_11_portal_strings.txt`
  - `deliverables/submissions/round_11_portal_strings.json`
  - `deliverables/submissions/round_11_hybrid_debug.json`
- Reflection draft:
  - `deliverables/reflections/round_11_reflection.md`

Validation:
- `execution/propose_round_11_candidates.py` executed successfully against the Round 10 local artifacts.
- Portal strings passed six-decimal formatting checks.
- All Round 11 candidates are within bounds and are not exact existing portal duplicates.
- Unit tests passed: `python -m unittest tests\test_bo_core.py` ran `7` tests successfully.
