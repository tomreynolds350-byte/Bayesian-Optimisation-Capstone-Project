# Round 12 Work Log (ML Student Notes)

## Why this document exists
You asked me to continue the BBO capstone in the same style as prior weeks, using the new Round 11 outputs to assess challenge progress and prepare the Round 12 submission. This week also required a PCA lens: variance, principal directions, dimensionality reduction, and removing redundant search behaviour while preserving useful exploration.

## 1) Round 11 ingestion from local submission artifacts
What I used:
- `deliverables/submissions/round_11_inputs_batched.txt`
- `deliverables/submissions/round_11_outputs.txt`

What was done:
- Created the Round 11 batched input helper by appending the submitted Round 11 input batch to the existing Round 10 batched input history.
- Parsed the latest batch from the Round 11 outputs file.
- Appended the Round 11 `(x, y)` pair into each function's `initial_data/function_*/` arrays.
- Wrote the canonical Round 11 output snapshot to `deliverables/submissions/round_11_outputs_canonical.txt`.

Current sample counts after Round 11 ingestion:
- f1: 21
- f2: 21
- f3: 26
- f4: 41
- f5: 31
- f6: 31
- f7: 41
- f8: 51

## 2) Round 11 outcomes and challenge stats
Observed change (`round_11_output - round_10_output`):
- f1: down by `-8.73e-11`
- f2: up by `+0.0818`
- f3: down by `-0.0447`
- f4: up by `+6.1125`
- f5: up by `+215.0950`
- f6: down by `-0.0978`
- f7: up by `+0.3331`
- f8: up by `+0.0456`

Objective impact (maximize each function):
- `5/8` improved vs Round 10.
- `7/8` improved vs the Round 1 baseline, with f1 effectively still in a near-zero signal regime.
- Round 11 average submitted-round rank: `4.25` with median rank `3.0`.
- Round 11 currently holds the best submitted result in `2/8` functions:
  - f5, f7
- Round 11 also set new all-time bests (initial data + submitted rounds) in the same `2/8` functions:
  - f5, f7

Current best submitted-round source:
- f1: Round 10
- f2: Round 6
- f3: Round 9
- f4: Round 7
- f5: Round 11
- f6: Round 10
- f7: Round 11
- f8: Round 7

Current all-time best source:
- f1: Round 10
- f2: Round 6
- f3: Round 9
- f4: Round 7
- f5: Round 11
- f6: Round 10
- f7: Round 11
- f8: Round 7

Interpretation:
- Round 11 was useful but uneven. It was very strong for f5 and f7, and it nearly recovered f4 to its Round 7 best.
- f2 and f8 improved without retaking their older bests.
- f3 and f6 are the main correction targets for Round 12.
- f1 remains difficult to interpret because the output scale is essentially zero except near very narrow regions.

## 3) Module 23 PCA lens and code review
The Module 23 material emphasised:
- principal components as directions of maximum variance,
- explained variance ratios and cumulative variance for deciding how many components to keep,
- loadings as each original variable's contribution to a component,
- the importance of centring and scaling before PCA,
- and the use of PCA for dimensionality reduction, redundancy reduction, visualisation, and noise filtering.

Code review outcome:
- I kept the core `bo_core.py` optimiser intact. The existing trust-region hybrid already uses local modelling, GP/NN adaptive weighting, classification evidence, novelty, and boundary-aware scoring.
- I added a scoped Round 12 wrapper, `execution/propose_round_12_candidates.py`, with standardized-input PCA diagnostics.
- The new diagnostics record explained variance ratios, cumulative variance, components needed for 80 percent and 90 percent variance, dominant PC loadings, first-three PC correlations with output, and the submitted candidate's PC-space position relative to the top-output cluster.
- This does not force a linear PCA model onto the black boxes. It uses PCA as an audit tool for variance, redundancy, and explanation while keeping the nonlinear surrogate search unchanged.

PCA signals from the Round 12 debug output:
- f5: PC1 explains `61.5%` of input variance and correlates `+0.892` with output, matching the all-high boundary direction.
- f8: PC1 correlates `+0.837` with output, suggesting a strong low-early-coordinate/high-later-coordinate pattern.
- f6: PC1 correlates `-0.790` with output, so movement along that recipe ridge is a major driver of performance.
- f7: PC1 correlates `-0.666` with output, mostly involving dimensions 1, 6, and 4.
- f4: PC1 correlates `-0.605` with output and the candidate stays near the tight top cluster.
- f1 has weak PC-output correlations, reinforcing that its apparent structure remains unreliable.

## 4) Round 12 strategy summary
Round 12 keeps the exploit-profile trust-region hybrid and uses PCA diagnostics to decide where to simplify or where to keep testing variation:
- f1: UCB, close to the Round 10 best point but still treated cautiously because PCA and surrogate diagnostics show weak signal.
- f2: UCB, almost a duplicate of the high-performing Round 6/Round 9/Round 11 neighbourhood. This is deliberate exploitation because f2 is close to its best but not yet over it.
- f3: UCB, returns to the high-`x2` family after Round 11's high-`x1`, low-`x2` probe underperformed.
- f4: UCB, tight local refinement near the Round 7/Round 11 basin where current evidence is strongest.
- f5: EI plus manual boundary probe. Round 11 set a new all-time best, so Round 12 pushes the same upper-corner principal direction further outward.
- f6: EI, boundary-of-top-cluster probe that partially returns toward the Round 9/Round 10 recipe ridge after Round 11 worsened.
- f7: EI, follows the new all-time-best basin while testing lower `x2`/`x3` within the same broad PCA direction.
- f8: EI, stays in the stable high-performing family with low early coordinates and high `x5`/`x6`.

## 5) Official Round 12 query set prepared
Canonical portal strings (`deliverables/submissions/round_12_portal_strings.txt`):
- function_1: `0.350638-0.526566`
- function_2: `0.696130-0.900975`
- function_3: `0.770755-0.942897-0.362322`
- function_4: `0.403980-0.413140-0.389974-0.426385`
- function_5: `0.997203-0.997090-0.997275-0.997338`
- function_6: `0.459818-0.583045-0.585903-0.803874-0.032185`
- function_7: `0.072728-0.139400-0.055411-0.194795-0.337188-0.698055`
- function_8: `0.173389-0.031919-0.039742-0.033497-0.946549-0.770304-0.106531-0.534653`

## 6) Artifacts created/updated
- New execution wrapper:
  - `execution/propose_round_12_candidates.py`
- New Round 11 helper/snapshot:
  - `deliverables/submissions/round_11_inputs_batched.txt`
  - `deliverables/submissions/round_11_outputs_canonical.txt`
- Round 12 canonical files:
  - `deliverables/submissions/round_12_inputs.txt`
  - `deliverables/submissions/round_12_portal_strings.txt`
  - `deliverables/submissions/round_12_portal_strings.json`
  - `deliverables/submissions/round_12_hybrid_debug.json`
- Reflection draft:
  - `deliverables/reflections/round_12_reflection.md`

Validation:
- `execution/propose_round_12_candidates.py` executed successfully against the Round 11 local artifacts.
- Portal strings passed six-decimal formatting checks.
- All Round 12 candidates are within bounds and are not exact existing portal duplicates.
- Unit tests passed: `python -m unittest tests\test_bo_core.py` ran `7` tests successfully.
