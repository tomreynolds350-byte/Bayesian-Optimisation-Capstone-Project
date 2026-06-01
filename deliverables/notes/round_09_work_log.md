# Round 09 Work Log (ML Student Notes)

## Why this document exists
You asked me to continue the BBO capstone in the same style as previous weeks, but with three technical upgrades:
- add local trust-region search,
- weight GP vs NN more adaptively based on validation quality per function,
- reconsider the self-imposed boundaries, especially for function 5.

The Module 18 transcript hint was the key research signal here: the NeurIPS winners used ensembles, local modelling, and boundary-aware reasoning because the challenge functions are non-stationary and can behave differently in different parts of the search space.

## 1) Round 8 ingestion from local submission artifacts
What I used:
- `deliverables/submissions/round_08_inputs_batched.txt`
- `deliverables/submissions/round_08_outputs.txt` (latest batch = Round 8 outputs)

What was done:
- Parsed the latest batch (Round 8 feedback).
- Appended one `(x, y)` row per function into the optimisation dataset.
- Wrote canonical Round 8 outputs to `deliverables/submissions/round_08_outputs_canonical.txt`.

Sample counts after append:
- f1: 18
- f2: 18
- f3: 23
- f4: 38
- f5: 28
- f6: 28
- f7: 38
- f8: 48

## 2) Round 8 outcomes and challenge stats
Observed change (`round_08_output - round_07_output`):
- f1: flat at `0.0000`
- f2: up by `+0.3233`
- f3: down by `-0.0548`
- f4: down by `-1.5834`
- f5: up by `+43.3374`
- f6: up by `+0.0253`
- f7: down by `-0.2243`
- f8: down by `-0.0090`

Objective impact:
- `4/8` improved vs Round 7.
- `8/8` improved vs the Round 1 baseline.
- Round 8 average submitted-round rank: `3.25`.
- Round 8 currently holds the best submitted result in `1/8` functions:
  - f1

Current best submitted-round source:
- f1: Round 8
- f2: Round 6
- f3: Round 6
- f4: Round 7
- f5: Round 6
- f6: Round 3
- f7: Round 6
- f8: Round 7

Interpretation:
- Overall progress is still positive, but Round 8 confirmed that the older global GP+NN workflow was plateauing.
- The next improvement needed to come from modelling the search space more locally rather than only retuning one global surrogate.

## 3) What changed technically for Round 9
Three upgrades were implemented in `execution/bo_core.py`:

1. Local trust-region search:
- built several local regions around distinct top-performing points,
- fit local GP models inside those regions,
- blended global acquisition with local trust-region acquisition.

2. Adaptive GP vs NN weighting:
- GP weight now depends on GP leave-one-out validation quality,
- NN weight now depends on MLP cross-validation quality,
- weak models are automatically down-weighted per function instead of using one fixed global ratio.

3. Boundary-policy adaptation:
- when top observations consistently hug a boundary, the code can relax the search ceiling and boundary margin,
- this was enabled for Round 9.

Practical effect:
- UCB remained active on weaker / less-settled functions:
  - f1, f2, f3, f6
- EI remained active on stronger local basins:
  - f4, f5, f7, f8

## 4) Function 5 boundary rethink
This was the most important special case.

Evidence:
- the top three submitted observations for f5 are all in the same upper-corner basin,
- Round 8 again returned a very strong value there (`7179.64`),
- the old hard ceiling of `0.98` looked increasingly artificial.

Round 9 boundary policy for f5:
- input high was relaxed from `0.98` to an effective `0.999`,
- boundary margin shrank from `0.03` to `0.00245`,
- a manual outward boundary probe was applied after candidate generation.

Model candidate before the manual probe:
- `0.993209-0.996453-0.991388-0.996141`

Final submitted f5 probe:
- `0.989209-0.989027-0.989324-0.989426`

Interpretation:
- this is a controlled test of the hypothesis that the optimum may continue beyond the old `0.98` cap.
- It is more aggressive than the previous safeguard, but that matches the new goal: maximise final-round performance rather than protect the older heuristic boundary.

## 5) Final Round 9 strategy
Final policy used:
- exploit profile with trust-region augmentation,
- adaptive GP/NN weighting per function,
- evidence-based local models for non-stationary regions,
- boundary relaxation enabled,
- explicit f5 outward boundary probe.

Implementation used:
- `execution/propose_round_09_candidates.py`

## 6) Official Round 9 query set prepared
Canonical portal strings (`deliverables/submissions/round_09_portal_strings.txt`):
- function_1: `0.551504-0.826513`
- function_2: `0.696884-0.896844`
- function_3: `0.847038-0.949207-0.494425`
- function_4: `0.402247-0.507053-0.430799-0.344480`
- function_5: `0.989209-0.989027-0.989324-0.989426`
- function_6: `0.455297-0.314336-0.592965-0.639401-0.031641`
- function_7: `0.073862-0.359053-0.217911-0.173571-0.217869-0.663823`
- function_8: `0.036199-0.038604-0.039118-0.072420-0.929391-0.605160-0.080717-0.345613`

## 7) Artifacts created/updated
- New execution wrapper:
  - `execution/propose_round_09_candidates.py`
- New Round 8 batched input helper:
  - `deliverables/submissions/round_08_inputs_batched.txt`
- Round 8 canonical output snapshot:
  - `deliverables/submissions/round_08_outputs_canonical.txt`
- Round 9 canonical files:
  - `deliverables/submissions/round_09_inputs.txt`
  - `deliverables/submissions/round_09_portal_strings.txt`
  - `deliverables/submissions/round_09_portal_strings.json`
  - `deliverables/submissions/round_09_hybrid_debug.json`

Validation:
- Required smoke test produced `env ok`.
- Per your machine instruction, I did not run the broad full test suite.
- The coursework script executed directly with:
  - `C:\GitProjects\ImperialCapstone\.venv\Scripts\python.exe execution\propose_round_09_candidates.py --inputs-path deliverables\submissions\round_08_inputs_batched.txt --outputs-path deliverables\submissions\round_08_outputs.txt`
