"""Reproduce the starting mutation step sensitivity study in the test report."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from analysis.stats import load_runs, summary_table
from benchmarks.functions import BENCHMARKS
from experiments.runner import TARGET, evals_to_target, save
from ga.engine import run_ga


# Only the starting step changes. Seeds 30–59 are separate from the main study.
FUNCTIONS = tuple(BENCHMARKS)
STEPS = (0.05, 0.10, 0.20)
SEEDS = range(30, 60)
DIMENSION = 10
BUDGET = 20_000


def run_trial(trial):
    function, step, seed = trial
    problem = BENCHMARKS[function]
    result = run_ga(
        problem["fn"], DIMENSION, problem["lower"], problem["upper"], seed, BUDGET,
        # -inf target means it never stops early, so every run uses the full budget
        settings={"mutation_step": step, "target_fitness": float("-inf")},
    )
    row = {
        "suite": "sensitivity",
        "algorithm": f"ga_step_{step:.2f}",
        "function": function,
        "dim": DIMENSION,
        "seed": seed,
        "initial_step_fraction": step,
        "max_evals": BUDGET,
        "evaluations": result["evaluations"],
        "best_fitness": result["best_fitness"],
        "success": result["best_fitness"] < TARGET,
        "evals_to_target": evals_to_target(result["history"]),
    }
    return row, result["history"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("results/sensitivity"))
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--functions", nargs="+", choices=FUNCTIONS, default=FUNCTIONS)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be at least one")

    # Run every combination of selected benchmarks, starting steps and seeds.
    trials = list(product(dict.fromkeys(args.functions), STEPS, SEEDS))
    print(f"Running {len(trials)} sensitivity trials with {args.workers} worker(s).", flush=True)
    if args.workers == 1:
        results = list(map(run_trial, trials))
    else:
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            results = list(pool.map(run_trial, trials))

    save(results, args.out)
    summary = summary_table(load_runs(args.out / "runs.csv"))
    summary.to_csv(args.out / "summary.csv", index=False)
    print(f"Saved sensitivity runs, histories and summary to {args.out}")


if __name__ == "__main__":
    main()
