# Evolutionary Algorithms Project

CS6524 group project. A real-valued genetic algorithm minimises five continuous benchmark functions. Uniform random search and Gaussian hill climbing provide reference optimisers. The search operators are implemented directly in Python with NumPy.

## Install and test

Use Python 3.12 or newer. In PowerShell, open the repository root and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest
```

## Interview demo

In PowerShell at the repository root, run:

```powershell
.\.venv\Scripts\python.exe -m experiments.demo
```

The demo runs the GA with a shrinking step, the fixed-step variant, hill climbing and random search on Sphere, Rosenbrock and Rastrigin. Each live run uses 10 dimensions, seed 0 and exactly 10,000 objective calls. It then reads the saved 30-run medians from [results/main/runs.csv](results/main/runs.csv) and opens the saved Sphere convergence plot in Edge on this Windows setup. Use `--no-open` for terminal-only rehearsal.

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

## Project documentation

- [Design and interview walkthrough](docs/design.md)
- [Test report and benchmark evidence](docs/test_report.md)
- [Research and design journal](journal/journal.md)
- [AI usage declaration](docs/ai_declaration.md)
