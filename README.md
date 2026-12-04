# Evolutionary Algorithms Project

CS6524 group project. A real-valued genetic algorithm minimises five continuous benchmark functions. Uniform random search and Gaussian hill climbing provide reference optimisers. The search operators are implemented directly in Python with NumPy.

## Install and test

Use Python 3.12 or newer. In PowerShell, open the repository root and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest
```

On Linux or macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest
```

All 59 tests should pass. The rest of this README uses PowerShell paths. On Linux or macOS, replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`.

### Dependencies and versions

Listed in [requirements.txt](requirements.txt). No EA frameworks are used. The results in this repository were produced with:

| Package | Version |
|---|---|
| Python | 3.14.2 |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| pandas | 3.1.2 |
| matplotlib | 3.11.2 |
| pytest | 8 or newer |

## Interview demo

In PowerShell at the repository root, run:

```powershell
.\.venv\Scripts\python.exe -m experiments.demo
```

The demo runs the GA with a shrinking step, the fixed-step variant, hill climbing and random search on Sphere, Rosenbrock, Rastrigin, Ackley and Griewank. Each live run uses 10 dimensions, seed 0 and exactly 10,000 objective calls. It then reads the saved 30-run medians from [results/main/runs.csv](results/main/runs.csv) and opens the generated `results/main/demo.html` page in Edge on this Windows setup. The page works offline. Use `--no-open` to generate it without opening a browser.

Choose a benchmark to show its landscape. **2D finishes** shows where each method found its best point in a separate two-variable run (seed 0, 10,000 calls per method). The table gives coordinates, distances and scores. On Rosenbrock, the diamond marks the origin and the star marks the minimum at `(1, 1)`.

Switch to **10D live run** or **30D saved study** to show how the methods improve during each comparison. The saved plots use 300,000 calls per method per run. Both sets of final scores appear below the charts in these views.

The opening page has charts for all five benchmarks. **Key takeaway** explains what made the best points score well in the live runs. The saved views relate the curves to the mutation schedule and show how often shrinking beat fixed-step across matched seeds.

For the assessment, show **Rastrigin** in 2D and then switch to the 10D run. Open **Paired results** at 30D Rastrigin to show the win and loss bars, a worked seed pair and the Holm-adjusted result. All three bars use the same seed scale. The benchmark selector covers all five functions and shows their bounds and minimisers. **Sensitivity** shows all five benchmarks together or one at a time and applies Holm across the ten step comparisons. The evidence views read saved CSVs and work offline.

**Literature comparison** shows the five 30D benchmarks against Yao et al.’s published means. The exact-score table expands to show the matched starting ranges and per-function evaluation budgets. The key findings and comparison limits stay visible. The demo reads the saved runs from `results/yao/runs.csv`.

## Run one seeded comparison

Run this example from the repository root in PowerShell. It uses 10-dimensional Sphere, seed 42 and a small evaluation cap. The GA target override makes all three methods consume the whole cap.

```powershell
@'
from baselines.hill_climber import run_hill_climber
from baselines.random_search import run_random_search
from benchmarks.functions import BENCHMARKS
from ga.engine import run_ga

case = BENCHMARKS["sphere"]
args = (case["fn"], 10, case["lower"], case["upper"], 42, 1000)
runs = {
    "ga": run_ga(*args, settings={"target_fitness": float("-inf")}),
    "random_search": run_random_search(*args),
    "hill_climber": run_hill_climber(*args),
}
for name, result in runs.items():
    print(name, result["best_fitness"], result["evaluations"])
'@ | .\.venv\Scripts\python.exe -
```

Each row prints the method, its lowest observed objective value and its evaluation count. All five functions have a minimum of zero. Each run returns `best_x`, `best_fitness`, `evaluations`, `history` and `seed`. Plot `history["best"]` against `history["evals"]` to see improvement during a run.

## Configure and reproduce

- Choose `sphere`, `rosenbrock`, `rastrigin`, `ackley` or `griewank` from `BENCHMARKS`. Set the dimension, explicit seed and positive evaluation budget.
- The GA defaults are in [ga/settings.py](ga/settings.py). Pass `settings={"adaptive_mutation": False}` for fixed-step mutation. The normal GA target is fitness strictly below `1e-8`. Both baselines run to the supplied cap.
- Record the function, bounds, dimension, budget, seed, GA overrides and the version of the repository and dependencies. For the D = 30 published comparison, use the caps and target override in the [literature notes](docs/literature_notes.md).

## Reproduce the results

Every run is seeded: seeds 0-29 for the main and Yao studies, 30-59 for the sensitivity study. The same seed gives the same result. The full studies take a long time, so start with the quick check.

```powershell
# Quick check: 3 seeds and a small budget, under a minute
.\.venv\Scripts\python.exe -m experiments.runner --suite main --quick --out .venv/reproduced/quick

# Full studies
.\.venv\Scripts\python.exe -m experiments.runner --suite main --workers 4 --out .venv/reproduced/main
.\.venv\Scripts\python.exe -m experiments.runner --suite yao --workers 4 --out .venv/reproduced/yao
.\.venv\Scripts\python.exe -m experiments.sensitivity --workers 4 --out .venv/reproduced/sensitivity

# Tables, figures and significance tests
.\.venv\Scripts\python.exe -m analysis.report --suite main --results .venv/reproduced
.\.venv\Scripts\python.exe -m analysis.report --suite yao --results .venv/reproduced
.\.venv\Scripts\python.exe -m analysis.paired --suite main --results .venv/reproduced
.\.venv\Scripts\python.exe -m analysis.paired --suite sensitivity --results .venv/reproduced
```

Leave out `--results .venv/reproduced` to run the analysis on the saved results in `results/` instead.

## How to read the output

Saved results are in `results/main/`, `results/yao/` and `results/sensitivity/`.

| File | What it contains |
|---|---|
| `runs.csv` | One row per run: algorithm, function, dimension, seed, budget, evaluations used, final `best_fitness`, whether it reached the target, and evaluations to target. |
| `summary.md` / `summary.csv` | Best, worst, mean, median and standard deviation of `best_fitness` over the 30 seeds, plus success rate, for each configuration. |
| `paired.csv` | Significance tests: wins, losses, median difference and Holm-adjusted p-value for each comparison. Adjusted p below 0.05 means a significant difference. |
| `figures/` | Convergence curves (median best-so-far against evaluations, interquartile range shaded) and final-fitness box plots. |

- **Lower fitness is better.** Every function has a minimum of 0.
- Plots use a **log scale**, so each grid line is a factor of 10.
- **Success** means `best_fitness` below `1e-8`.

## Project documentation

- [Design and interview walkthrough](docs/design.md)
- [Test report and benchmark evidence](docs/test_report.md)
- [Research and design journal](journal/journal.md)
- [AI usage declaration](docs/ai_declaration.md)
