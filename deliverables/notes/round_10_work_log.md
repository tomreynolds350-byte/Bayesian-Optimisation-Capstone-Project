# Round 10 Work Log (ML Student Notes)

## Why this document exists
You asked me to continue the BBO capstone in the same style as prior weeks, using the new Round 9 outputs to assess progress and prepare the Round 10 submission plus the transparency-focused reflection for Module 21.

## 1) Round 9 ingestion from local submission artifacts
What I used:
- `deliverables/submissions/round_09_inputs_batched.txt`
- `deliverables/submissions/round_09_outputs.txt` (latest batch = Round 9 outputs)

What was done:
- Parsed the latest batch (Round 9 feedback).
- Confirmed the optimisation dataset now contains the Round 9 observations.
- Wrote canonical Round 9 outputs to `deliverables/submissions/round_09_outputs_canonical.txt`.

Current sample counts after Round 9 ingestion:
- f1: 19
- f2: 19
- f3: 24
- f4: 39
- f5: 29
- f6: 29
- f7: 39
- f8: 49

Note:
- The Round 10 proposer was regenerated more than once while I improved debug transparency, so the duplicate guard in the ingestion code was triggered on later reruns. That is expected and confirms the generation step is idempotent.

## 2) Round 9 outcomes and challenge stats
Observed change (`round_09_output - round_08_output`):
- f1: up by `+5.44e-33` (still effectively near zero, but slightly better)
- f2: down by `-0.0136`
- f3: up by `+0.0963`
- f4: up by `+0.0684`
- f5: up by `+682.0707`
- f6: up by `+0.0406`
- f7: up by `+0.5143`
- f8: down by `-0.0509`

Objective impact (maximize each function):
- `6/8` improved vs Round 8.
- `8/8` improved vs the Round 1 baseline.
- Round 9 average submitted-round rank: `2.00`.
- Round 9 currently holds the best submitted result in `5/8` functions:
  - f1, f3, f5, f6, f7
- Round 9 set new all-time bests (initial data + submitted rounds) in `4/8` functions:
  - f3, f5, f6, f7

Current best submitted-round source:
- f1: Round 9
- f2: Round 6
- f3: Round 9
- f4: Round 7
- f5: Round 9
- f6: Round 9
- f7: Round 9
- f8: Round 7

Current all-time best source:
- f1: initial set
- f2: Round 6
- f3: Round 9
- f4: Round 7
- f5: Round 9
- f6: Round 9
- f7: Round 9
- f8: Round 7

Interpretation:
- Round 9 was the strongest submission round so far.
- The trust-region hybrid, adaptive GP/NN weighting, and relaxed f5 boundary policy appear to be genuine improvements rather than noise.
- The remaining weak spots are mostly concentrated in f2, f4, and f8, where earlier rounds still hold the top submitted values.

## 3) Why Round 10 keeps the Round 9 strategy family
Round 9 was strong enough that a full strategy reset would have been unjustified. For Round 10, I kept:
- trust-region search,
- adaptive GP-versus-NN weighting,
- selective EI only when the evidence is strong,
- and the explicit f5 boundary probe.

Round 10 acquisition split from the debug diagnostics:
- UCB on less-settled functions:
  - f1, f2, f3, f6
- EI on stronger local basins:
  - f4, f5, f7, f8

Transparency improvement added this week:
- the Round 8/9/10 wrapper scripts now record the actual submitted candidate in the debug JSON, including submitted portal key, novelty distance, and boundary distance.
- this matters for f5, where a manual boundary override can replace the model’s raw pre-probe candidate.

## 4) Function-level reasoning for Round 10
- f1: stayed exploratory because the signal is still weak and both GP and NN validation remain poor; the chosen point is a more novel interior probe.
- f2: kept UCB because the function is still below its Round 6 best and `z_best` remains below the EI threshold; the new point nudges around the known basin without collapsing to an exact duplicate.
- f3: Round 9 set a new best, but confidence is still not strong enough for EI; the new candidate continues probing the successful high-`x1`, high-`x2` region with a different third coordinate.
- f4: retained EI because the surrogates validate strongly, but searched a different point in the same basin because Round 7 is still the benchmark.
- f5: repeated corner-boundary success justified another controlled outward probe above the old `0.98` ceiling.
- f6: Round 9 became the new best, but `z_best` still sits below the exploit threshold, so UCB continues along the improving ridge.
- f7: Round 9 became the new best and the basin is now strong enough for EI-based local refinement.
- f8: kept EI because the basin is stable and well-modelled, but diversified within that region because Round 7 still edges Round 9.

## 5) Official Round 10 query set prepared
Canonical portal strings (`deliverables/submissions/round_10_portal_strings.txt`):
- function_1: `0.370977-0.526204`
- function_2: `0.701093-0.064654`
- function_3: `0.941249-0.950004-0.086847`
- function_4: `0.173534-0.418004-0.564732-0.382607`
- function_5: `0.991748-0.991657-0.991806-0.991856`
- function_6: `0.473583-0.431399-0.757599-0.794914-0.138665`
- function_7: `0.040654-0.384996-0.184862-0.193646-0.271462-0.707340`
- function_8: `0.050925-0.050248-0.190178-0.037097-0.810634-0.699137-0.034023-0.457075`

## 6) Artifacts created/updated
- New execution wrapper:
  - `execution/propose_round_10_candidates.py`
- Updated execution wrappers to record submitted candidates explicitly:
  - `execution/propose_round_08_candidates.py`
  - `execution/propose_round_09_candidates.py`
  - `execution/propose_round_10_candidates.py`
- New Round 9 batched input helper:
  - `deliverables/submissions/round_09_inputs_batched.txt`
- Round 9 canonical output snapshot:
  - `deliverables/submissions/round_09_outputs_canonical.txt`
- Round 10 canonical files:
  - `deliverables/submissions/round_10_inputs.txt`
  - `deliverables/submissions/round_10_portal_strings.txt`
  - `deliverables/submissions/round_10_portal_strings.json`
  - `deliverables/submissions/round_10_hybrid_debug.json`
- Reflection draft:
  - `deliverables/reflections/round_10_reflection.md`

Validation:
- `execution/propose_round_10_candidates.py` executed successfully against the Round 9 artifacts.
- The saved debug JSON now includes `submitted_candidate_*` fields for all functions.
- A full `unittest` rerun was started earlier but interrupted before completion, so I am not claiming a completed full test pass for this round.
