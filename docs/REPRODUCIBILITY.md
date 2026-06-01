# Reproducibility Guide

## Preconditions

- Python 3.13 or a compatible Python 3 environment.
- Dependencies installed from `requirements.txt`.
- Repository root as the working directory.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Primary Review Path

The recommended route for assessors and peers is the notebook:

```powershell
jupyter lab notebooks/final_method_and_results.ipynb
```

The notebook loads the final round history, rebuilds the result tables, and displays the optimisation progress figures.

## Static Result Files

The final public repository includes generated summary artefacts:

- `results/round_output_history.csv`
- `results/final_best_by_function.csv`
- `figures/round_average_rank.png`
- `figures/function_outputs_by_round.png`
- `figures/function_5_final_jump.png`

These files are derived from `deliverables/submissions/round_13_outputs.txt`.

## Regenerating Results Tables and Figures

From the repository root:

```powershell
python - <<'PY'
import ast, csv, re
from pathlib import Path
import numpy as np

root = Path('.')
text = (root / 'deliverables' / 'submissions' / 'round_13_outputs.txt').read_text(encoding='utf-8')
clean = re.sub(r'np\.float64\(([^()]*)\)', r'\1', text)
outputs = np.asarray([ast.literal_eval(line) for line in clean.splitlines() if line.strip()], dtype=float)
print(outputs.shape)
print(outputs[-1])
PY
```

The full figure-generation logic is also present in the code cells of `notebooks/final_method_and_results.ipynb`.

## Replaying Candidate Generation

The public `initial_data/` arrays include the final Round 13 observations for complete result analysis. The historical submitted candidates and debug records are therefore the authoritative record of what was run at each round.

To inspect the final-round policy, read:

- `execution/propose_round_13_candidates.py`
- `deliverables/submissions/round_13_inputs.txt`
- `deliverables/submissions/round_13_portal_strings.txt`
- `deliverables/submissions/round_13_hybrid_debug.json`

To rerun a round wrapper for experimentation, use a copy of the repository and avoid overwriting official artefacts by setting a new prefix:

```powershell
python execution/propose_round_13_candidates.py `
  --inputs-path deliverables/submissions/round_12_inputs_batched.txt `
  --outputs-path deliverables/submissions/round_12_outputs.txt `
  --skip-ingest `
  --prefix round_13_rerun
```

Because stochastic candidate generation and local package versions can influence low-level tie-breaking, the submitted artefacts should be treated as the canonical project record.

## Validation Checklist

- Confirm that `initial_data/` contains eight `function_*` folders.
- Confirm that `round_13_outputs.txt` contains 13 submitted output rows.
- Confirm that `results/final_best_by_function.csv` matches the README table.
- Confirm that the notebook runs without missing-file errors.
- Confirm that no course source dumps, virtual environments, caches or external BBO repositories are included.
