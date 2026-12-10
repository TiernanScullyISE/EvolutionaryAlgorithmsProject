"""Experiment runner: repeated seeded runs of every algorithm on every benchmark.

Two suites:
- main: D = 10 and 30, budget 10000 x D. Used for the baseline comparison and the ablation.
- yao:  D = 30, budget matched per function to Yao, Liu & Lin (1999), see docs/literature_notes.md.
        The GA's early stop is switched off so every run uses the full budget, like the paper.

Usage:
    python3 -m experiments.runner --suite main
    python3 -m experiments.runner --suite yao --algorithms ga ga_fixed
    python3 -m experiments.runner --suite main --quick     # small smoke run
"""

import argparse
import csv
import gzip
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from baselines.hill_climber import run_hill_climber
from baselines.random_search import run_random_search
from benchmarks.functions import BENCHMARKS
from ga.engine import run_ga

TARGET = 1e-8   # success threshold, same as the GA's target_fitness
SEEDS = list(range(30))   # every method uses seeds 0-29, so run i of one method pairs with run i of another

# Yao et al. (1999) totals: 100 initial + 100 x generations (docs/literature_notes.md)
YAO_BUDGETS = {
    "sphere": 150_100,
    "rosenbrock": 2_000_100,
    "rastrigin": 500_100,
    "ackley": 150_100,
    "griewank": 200_100,
}

ALGORITHM_NAMES = ["ga", "ga_fixed", "random_search", "hill_climber"]


def run_algorithm(name, fn, dim, lower, upper, seed, max_evals, run_to_budget):
    """Run one algorithm by name. ga_fixed is the ablation: same GA, mutation step not decayed."""
    if name in ("ga", "ga_fixed"):
        # "ga" is ours with the shrinking step, "ga_fixed" is the same GA with it switched off
        settings: dict = {"adaptive_mutation": name == "ga"}
        if run_to_budget:
            settings["target_fitness"] = float("-inf")
        return run_ga(fn, dim, lower, upper, seed, max_evals, settings=settings)
    if name == "random_search":
        return run_random_search(fn, dim, lower, upper, seed, max_evals)
    if name == "hill_climber":
        return run_hill_climber(fn, dim, lower, upper, seed, max_evals)
    raise ValueError(f"unknown algorithm: {name}")


def evals_to_target(history, target=TARGET):
    """First recorded evaluation count where best-so-far is below target, or None if never reached.

    The GA records once per generation, so this is an upper bound within one generation.
    """
    for evals, best in zip(history["evals"], history["best"]):
        if best < target:
            return evals
    return None


def run_task(task):
    """One run. Takes a plain dict so it can be sent to a worker process."""
    problem = BENCHMARKS[task["function"]]
    start = time.perf_counter()
    result = run_algorithm(task["algorithm"], problem["fn"], task["dim"], problem["lower"],
                           problem["upper"], task["seed"], task["max_evals"], task["run_to_budget"])
    row = {
        "suite": task["suite"],
        "algorithm": task["algorithm"],
        "function": task["function"],
        "dim": task["dim"],
        "seed": task["seed"],
        "max_evals": task["max_evals"],
        "evaluations": result["evaluations"],
        "best_fitness": result["best_fitness"],
        "success": result["best_fitness"] < TARGET,
        "evals_to_target": evals_to_target(result["history"]),
        "seconds": round(time.perf_counter() - start, 3),
    }
    return row, result["history"]


def build_tasks(suite, algorithms, functions, dims, seeds, quick=False):
    """Every (algorithm, function, dim, seed) combination with its budget."""
    tasks = []
    for function in functions:
        for dim in dims:
            # Every algorithm gets exactly the same number of fitness calls for a given problem
            if suite == "yao":
                max_evals = YAO_BUDGETS[function]
            else:
                max_evals = 10_000 * dim
            if quick:
                max_evals = min(max_evals, 1_000 * dim)
            for algorithm in algorithms:
                for seed in seeds:
                    tasks.append({
                        "suite": suite, "algorithm": algorithm, "function": function,
                        "dim": dim, "seed": seed, "max_evals": max_evals,
                        "run_to_budget": suite == "yao",
                    })
    return tasks


def run_tasks(tasks, workers):
    """Run tasks in parallel. Results come back in task order, so output is deterministic."""
    if workers == 1:
        return [run_task(t) for t in tasks]
    # Runs are independent, so spread them over all CPU cores. map keeps the original order.
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(run_task, tasks, chunksize=1))


def save(results, out_dir):
    """runs.csv: one row per run. histories.json.gz: convergence curves keyed by run."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = [row for row, _ in results]
    with open(out_dir / "runs.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    histories = {
        f"{r['algorithm']}|{r['function']}|{r['dim']}|{r['seed']}": h for r, h in results
    }
    with gzip.open(out_dir / "histories.json.gz", "wt") as f:
        json.dump(histories, f)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run the benchmark experiments.")
    parser.add_argument("--suite", choices=["main", "yao"], default="main")
    parser.add_argument("--algorithms", nargs="+", default=ALGORITHM_NAMES, choices=ALGORITHM_NAMES)
    parser.add_argument("--functions", nargs="+", default=list(BENCHMARKS), choices=list(BENCHMARKS))
    parser.add_argument("--dims", nargs="+", type=int, default=None,
                        help="default: 10 30 for main, 30 for yao")
    parser.add_argument("--runs", type=int, default=len(SEEDS), help="number of seeds, starting at 0")
    parser.add_argument("--quick", action="store_true", help="3 seeds and a budget of 1000 x D")
    parser.add_argument("--workers", type=int, default=os.cpu_count())
    parser.add_argument("--out", default=None, help="default: results/<suite>")
    args = parser.parse_args(argv)

    dims = args.dims or ([30] if args.suite == "yao" else [10, 30])
    seeds = list(range(3 if args.quick else args.runs))
    out_dir = args.out or f"results/{args.suite}{'_quick' if args.quick else ''}"

    tasks = build_tasks(args.suite, args.algorithms, args.functions, dims, seeds, args.quick)
    print(f"{len(tasks)} runs, {args.workers} workers -> {out_dir}")
    start = time.perf_counter()
    results = run_tasks(tasks, args.workers)
    save(results, out_dir)
    print(f"done in {time.perf_counter() - start:.0f}s")


if __name__ == "__main__":
    main()
