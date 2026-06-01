# Black-Box Optimisation Capstone

This repository is my final public artefact for the Bayesian Black-Box Optimisation (BBO) capstone project. The task was to optimise eight unknown functions with different input dimensionalities, using a strict sequential feedback loop: submit one candidate vector per function, receive one scalar output, append the new evidence, and improve the next decision.

## Non-Technical Summary

This project is about finding the best settings for eight hidden systems when each test is limited and the internal formula is unknown. I began by exploring broadly, then gradually focused on regions that repeatedly produced stronger results. The final approach combined Bayesian optimisation, local trust-region search, neural-network and classifier checks, and careful validation of each submitted point. The strongest final result came from recognising that one function was improving at the boundary and testing a wider input region. The project shows a practical, evidence-led optimisation workflow that balances curiosity, discipline and results.

## Final Outcome

The final submitted round was the strongest overall round by average submitted rank. It set submitted bests for Functions 1, 5, 6 and 7, nearly matched Function 4's best, and came very close to the best Function 8 result.

| Function | Best submitted round | Best submitted output | Final round output | Final round rank |
| --- | ---: | ---: | ---: | ---: |
| f1 | 13 | `8.756477e-11` | `8.756477e-11` | 1 |
| f2 | 6 | `0.648889` | `0.497721` | 8 |
| f3 | 9 | `-0.026754` | `-0.041988` | 2 |
| f4 | 12 | `0.511953` | `0.511918` | 2 |
| f5 | 13 | `236959482.082500` | `236959482.082500` | 1 |
| f6 | 13 | `-0.232668` | `-0.232668` | 1 |
| f7 | 13 | `2.337469` | `2.337469` | 1 |
| f8 | 7 | `9.954251` | `9.953610` | 2 |

Detailed results are in [docs/RESULTS_SUMMARY.md](docs/RESULTS_SUMMARY.md), with CSV exports in [results/](results/) and figures in [figures/](figures/).

## Repository Map

- [notebooks/final_method_and_results.ipynb](notebooks/final_method_and_results.ipynb): notebook presentation of the method, data loading, score evolution and final results.
- [execution/](execution/): Python scripts used for ingestion, Bayesian optimisation, candidate generation, plotting and round wrappers.
- [initial_data/](initial_data/): cumulative evaluated NumPy arrays for all eight functions, including the final Round 13 observations.
- [deliverables/submissions/](deliverables/submissions/): submitted inputs, portal strings, outputs and debug JSON files by round.
- [deliverables/reflections/](deliverables/reflections/): weekly reflections and final discussion-board drafts.
- [deliverables/notes/](deliverables/notes/): work logs explaining round-by-round decisions.
- [deliverables/presentation/](deliverables/presentation/): final presentation material.
- [docs/DATASET_DATASHEET.md](docs/DATASET_DATASHEET.md): completed datasheet.
- [docs/MODEL_CARD.md](docs/MODEL_CARD.md): completed model card.
- [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md): setup and rerun guide.
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md): software and workflow architecture.

## Method in Brief

The strategy evolved across the project:

1. Early rounds: broad exploration using random/Latin-hypercube-style candidate pools, max-distance rules and UCB.
2. Middle rounds: Gaussian Process Bayesian optimisation with EI/UCB switching, boundary penalties, MLP regression and logistic/SVM region classifiers.
3. Later rounds: trust-region search around proven basins, adaptive GP-versus-MLP weighting, cluster/PCA diagnostics, duplicate guards and boundary relaxation where the evidence supported it.
4. Final round: mostly exploitative anchor refinements, plus a deliberate Function 5 out-of-hypercube probe after peer/class evidence showed that region was accepted and high value.

The main implementation is [execution/bo_core.py](execution/bo_core.py). The final round wrapper is [execution/propose_round_13_candidates.py](execution/propose_round_13_candidates.py).

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
jupyter lab notebooks/final_method_and_results.ipynb
```

To inspect the final static results without Jupyter:

```powershell
python - <<'PY'
import csv
from pathlib import Path
for row in csv.DictReader((Path('results') / 'final_best_by_function.csv').open()):
    print(row)
PY
```

## Data Note

The project data is small synthetic coursework data, so it is included directly as `.npy`, `.txt`, `.json` and `.csv` files. No large external datasets are hosted here. The original external reference repositories used for method ideas are linked in [docs/TECHNICAL_FOUNDATIONS.md](docs/TECHNICAL_FOUNDATIONS.md), not vendored into this public repository.

## Licence

This repository is public for capstone assessment and portfolio review. See [LICENSE](LICENSE) for reuse terms.
