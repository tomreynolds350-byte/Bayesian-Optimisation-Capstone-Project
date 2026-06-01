# Round 13 Work Log (ML Student Notes)

## Why this document exists
You asked me to continue the BBO capstone in the same style as prior weeks, using the new Round 12 outputs to assess challenge progress and prepare the final Round 13 submission. This week also required a reinforcement learning lens: exploration versus exploitation, MAB-style action selection, Q-learning feedback updates, MDP framing, and AlphaGo Zero style iterative improvement.

## 1) Round 12 ingestion from local submission artifacts
What I used:
- `deliverables/submissions/round_12_inputs_batched.txt`
- `deliverables/submissions/round_12_outputs.txt`

What was done:
- Created the Round 12 batched input helper by appending the submitted Round 12 input batch to the existing Round 11 batched input history.
- Parsed the latest batch from the Round 12 outputs file.
- Appended the Round 12 `(x, y)` pair into each function's `initial_data/function_*/` arrays.
- Wrote the canonical Round 12 output snapshot to `deliverables/submissions/round_12_outputs_canonical.txt`.
- Re-ran the final script after a debug-stat tolerance fix; the second run correctly detected the same Round 12 rows as duplicates and left the data unchanged.

Current sample counts after Round 12 ingestion:
- f1: 22
- f2: 22
- f3: 27
- f4: 42
- f5: 32
- f6: 32
- f7: 42
- f8: 52

## 2) Round 12 outcomes and challenge stats
Observed change (`round_12_output - round_11_output`):
- f1: up by `+3.19e-12`
- f2: down by `-0.0624`
- f3: up by `+0.0573`
- f4: up by `+0.1204`
- f5: up by `+191.0193`
- f6: down by `-0.0585`
- f7: down by `-0.0800`
- f8: down by `-0.0748`

Objective impact (maximize each function):
- `4/8` improved vs Round 11.
- `8/8` improved vs the Round 1 baseline.
- Round 12 average submitted-round rank: `3.375`, with median rank `2.0`.
- Round 12 is now the best whole submitted round by average rank.
- Round 12 currently holds the best submitted result in `2/8` functions:
  - f4, f5
- Round 12 also set new all-time bests (initial data + submitted rounds) in the same `2/8` functions:
  - f4, f5

Current best submitted-round source:
- f1: Round 10
- f2: Round 6
- f3: Round 9
- f4: Round 12
- f5: Round 12
- f6: Round 10
- f7: Round 11
- f8: Round 7

Current all-time best source:
- f1: Round 10
- f2: Round 6
- f3: Round 9
- f4: Round 12
- f5: Round 12
- f6: Round 10
- f7: Round 11
- f8: Round 7

Interpretation:
- Round 12 was the strongest overall submitted round, even though it only improved half the functions versus Round 11.
- f4 and f5 were clear wins: both set new current all-time bests.
- f1 improved from Round 11 but did not beat its Round 10 narrow-source hit.
- f2, f6, f7, and f8 softened from their best-known basins, so the final policy should not chase broad exploration there.
- The new class-group evidence on f5 changes the action space: the old unit hypercube was a self-imposed constraint, not necessarily a portal constraint.

## 3) Module 24 RL lens and code review
The Module 24 material emphasised:
- RL as trial-and-error learning from state, action, reward, and strategy updates.
- MAB action choice under uncertainty, especially the exploration-exploitation trade-off.
- MDPs for sequential decisions where current actions affect future states and rewards.
- Q-learning as model-free updating of state-action values from reward prediction errors.
- Model-based versus model-free RL, where planning with a model is more sample-efficient but can be wrong if the model is wrong.
- AlphaGo Zero as an example of self-play and autonomous improvement without relying on human-labelled examples.

Code review outcome:
- I kept the core `bo_core.py` optimiser intact. The existing trust-region hybrid still fits the project: GP/NN regression, classification cues, novelty, boundary policy, cluster diagnostics, and PCA diagnostics.
- I added a scoped final wrapper, `execution/propose_round_13_candidates.py`.
- The wrapper records submitted-round progress metrics in `round_13_hybrid_debug.json`.
- The wrapper keeps the normal bounded trust-region hybrid for unsettled functions, but applies final-round manual policy where the evidence is clearer than the model drift.
- f5 receives a final-only out-of-hypercube override from the WhatsApp evidence: `3.5` in all four dimensions, the centre of the reported `3.0` to `4.0` interval.

## 4) Round 13 final strategy summary
Round 13 is a final-round exploitation policy with one informed risk:
- f1: tiny non-duplicate anchor refinement around the Round 10 best narrow-source hit.
- f2: tiny non-duplicate anchor refinement around the Round 6 best high-`x2` basin.
- f3: trust-region hybrid UCB, because the current top set is less settled and a controlled final probe may improve over the Round 9 best.
- f4: tiny non-duplicate anchor refinement around the new Round 12 best. The top cluster is tight, so wide model drift was rejected.
- f5: external-evidence override outside the unit hypercube: `3.5-3.5-3.5-3.5`.
- f6: non-duplicate anchor refinement around the Round 10 best recipe-like basin.
- f7: trust-region hybrid EI inside the current best cluster from Rounds 11-12.
- f8: trust-region hybrid UCB inside the stable high-performing family near the Round 7 best.

## 5) Official Round 13 query set prepared
Canonical portal strings (`deliverables/submissions/round_13_portal_strings.txt`):
- function_1: `0.371000-0.526200`
- function_2: `0.695200-0.896400`
- function_3: `0.050677-0.949486-0.512152`
- function_4: `0.404000-0.413000-0.390000-0.426300`
- function_5: `3.500000-3.500000-3.500000-3.500000`
- function_6: `0.470000-0.420000-0.755000-0.800000-0.130000`
- function_7: `0.029774-0.214784-0.146811-0.227860-0.325710-0.681356`
- function_8: `0.083341-0.042371-0.112298-0.064539-0.947189-0.576560-0.244292-0.367847`

## 6) Artifacts created/updated
- New execution wrapper:
  - `execution/propose_round_13_candidates.py`
- New Round 12 helper/snapshot:
  - `deliverables/submissions/round_12_inputs_batched.txt`
  - `deliverables/submissions/round_12_outputs_canonical.txt`
- Round 13 canonical files:
  - `deliverables/submissions/round_13_inputs.txt`
  - `deliverables/submissions/round_13_portal_strings.txt`
  - `deliverables/submissions/round_13_portal_strings.json`
  - `deliverables/submissions/round_13_hybrid_debug.json`
- Reflection draft:
  - `deliverables/reflections/round_13_reflection.md`

Validation:
- `execution/propose_round_13_candidates.py` executed successfully against the Round 12 local artifacts.
- Portal strings passed six-decimal formatting checks.
- All final candidates are non-duplicates at six decimal places.
- All candidates except f5 stay within the old bounded search convention; f5 intentionally uses the new out-of-hypercube evidence.
