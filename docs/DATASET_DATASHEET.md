# Datasheet for the BBO Capstone Dataset

## 1. Motivation

This dataset documents the complete optimisation history for my Black-Box Optimisation (BBO) capstone project. Its purpose is to support a sequential maximisation task: for each of eight unknown functions, I submitted one candidate input vector per round and received one scalar output from the challenge portal.

The dataset exists for three practical reasons:

- to preserve a transparent record of what was queried and what was observed;
- to support reproducibility of the optimisation decisions across rounds;
- to help readers judge the strengths, gaps and limits of the evidence behind the final strategy.

This is not a human-subject dataset. It contains numeric query vectors and numeric function evaluations only.

## 2. Composition

The repository contains:

- the original seed observations provided at the start of the project;
- one official submitted query per function for each of the 13 submitted rounds;
- the scalar outputs returned by the portal for all submitted rounds;
- portal-ready strings, debug JSON files, work logs and reflections that document how submissions were produced.

### Final Snapshot

- Number of functions: `8`
- Function dimensionalities: `2, 2, 3, 4, 4, 5, 6, 8`
- Original seed observations: `175`
- Submitted observations: `104` (`13` rounds x `8` functions)
- Total evaluated observations in the public `initial_data/` arrays: `279`

### Per-Function Structure

| Function | Dimensions | Initial seed observations | Final evaluated observations |
| --- | ---: | ---: | ---: |
| f1 | 2 | 10 | 23 |
| f2 | 2 | 10 | 23 |
| f3 | 3 | 15 | 28 |
| f4 | 4 | 30 | 43 |
| f5 | 4 | 20 | 33 |
| f6 | 5 | 20 | 33 |
| f7 | 6 | 30 | 43 |
| f8 | 8 | 40 | 53 |

### Formats and Storage

- `initial_data/function_*/initial_inputs.npy`: cumulative evaluated input vectors.
- `initial_data/function_*/initial_outputs.npy`: cumulative evaluated scalar outputs.
- `initial_data/function_*/initial_*_round00.npy`: original seed arrays preserved for reference.
- `deliverables/submissions/round_XX_inputs.txt`: official query vectors for each round.
- `deliverables/submissions/round_XX_portal_strings.txt` and `.json`: portal-ready submission strings.
- `deliverables/submissions/round_XX_outputs*.txt`: returned outputs after evaluation.
- `deliverables/submissions/round_XX_hybrid_debug.json`: diagnostics explaining candidate choice.
- `results/*.csv`: compact final result tables derived from the round history.

### Data Quality Notes

- The dataset is uneven by design: higher-dimensional functions started with larger seed sets.
- Sampling density is not uniform. Later rounds concentrate more heavily near promising basins.
- Function 5 is boundary-heavy in later rounds because repeated high values appeared near the upper-corner direction.
- The final Function 5 observation is intentionally outside the original unit-cube convention because late class evidence showed the portal accepted and rewarded that wider region.
- The arrays contain no missing values.
- Output scales differ sharply across functions, so raw values should not be pooled into one cross-function score without caution. Rank-based summaries are more informative for whole-round comparison.

## 3. Collection Process

The dataset was collected through the capstone's sequential feedback loop:

1. Load the available data for each function.
2. Generate one new candidate per function.
3. Submit portal strings in the required format.
4. Download returned outputs.
5. Append one new `(x, y)` pair per function.
6. Refit or update the optimisation policy for the next round.

### Time Frame

- First recorded submission artefact: `2026-01-29`.
- Final evaluated output snapshot: Round 13, recorded in `deliverables/submissions/round_13_outputs.txt`.
- Public repository preparation: Module 25 final submission stage.

### Query Generation Summary

- Round 1: exploration-first selection using random/Latin-hypercube-style candidate pools and a max-distance rule.
- Rounds 2-3: Gaussian Process surrogate with a Matern kernel, EI/UCB switching and soft boundary penalties.
- Rounds 4-5: exploration-heavy hybrid policy with UCB, novelty-floor filtering, MLP regression and logistic/SVM region checks.
- Rounds 6-8: controlled exploitation with lower UCB pressure and selective EI where incumbents were convincing.
- Rounds 9-12: trust-region hybrid with adaptive GP-versus-MLP weighting, local models around strong basins, cluster diagnostics and PCA diagnostics.
- Round 13: final exploitation policy, including anchor refinements around known basins and one Function 5 out-of-hypercube probe.

## 4. Preprocessing and Uses

### Preprocessing

The stored dataset is close to the raw optimisation record. The main transformations were:

- parsing portal strings into numeric vectors;
- appending new evaluations into cumulative `.npy` arrays;
- preserving original seed arrays as `round00` backups;
- checking for duplicates before appending new observations;
- formatting submitted vectors to six decimal places for portal entry;
- generating compact CSV summaries and figures for the final public repository.

No imputation or target normalisation was applied to the stored arrays. Some modelling code standardises data internally during fitting, but those derived transformations are not written back over the raw cumulative history.

### Intended Uses

This dataset is appropriate for:

- reproducing the capstone analysis and final results summary;
- auditing the exploration-exploitation balance over time;
- inspecting how official round submissions compared with returned evaluations;
- documenting assumptions, manual overrides and final-round evidence.

### Inappropriate Uses

This dataset should not be used as:

- a general benchmark for all black-box optimisers without strong caveats;
- evidence that the latent function formulae have been identified exactly;
- a fairness, demographic or social-impact dataset;
- a basis for high-stakes automated decisions outside this coursework context.

## 5. Distribution and Maintenance

The intended distribution point is the public GitHub repository submitted for the capstone. The data is small enough to be included directly in the repository. No large external datasets are hosted here.

Maintenance responsibility sits with the repository owner. The maintenance plan is conservative:

- preserve prior round artefacts rather than rewriting them;
- keep the original seed arrays available;
- update this datasheet if the repository location, licence or data scope changes.
