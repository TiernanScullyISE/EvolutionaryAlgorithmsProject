"""Run the interview demonstration and show the saved benchmark evidence."""

import argparse
import csv
import os
from pathlib import Path
from statistics import median
import subprocess
import webbrowser

from benchmarks.functions import BENCHMARKS
from experiments.runner import TARGET, run_algorithm


PROBLEMS = {
    "sphere": "smooth bowl",
    "rosenbrock": "narrow, curved valley",
    "rastrigin": "many local minima",
    "ackley": "rippled central basin",
    "griewank": "shallow bowl with ripples",
}
METHODS = {
    "ga": "GA, shrinking step",
    "ga_fixed": "GA, fixed step",
    "hill_climber": "Hill climber",
    "random_search": "Random search",
}
MAIN_RESULTS = Path(__file__).resolve().parents[1] / "results" / "main"
DEMO_SEED = 0
DEMO_BUDGET = 10_000


def run_demo_method(function, algorithm, dim):
    problem = BENCHMARKS[function]
    return run_algorithm(algorithm, problem["fn"], dim, problem["lower"], problem["upper"],
                         DEMO_SEED, DEMO_BUDGET, run_to_budget=True)


def live_comparison():
    # A quick live run: one seed, 10D, small budget, so it finishes in a few seconds
    print("LIVE DEMO | 10 dimensions, seed 0, 10,000 objective calls per method")
    print("Final best fitness is the lowest objective value seen. Lower is better.")
    print("The two GAs differ only in whether the Gaussian mutation step shrinks.")

    histories = {}
    finishes = {}
    for function, landscape in PROBLEMS.items():
        print(f"\n{function.title()} ({landscape})", flush=True)
        print(f"{'Method':<23} {'Final best':>12} {'Calls':>10}")
        for algorithm, label in METHODS.items():
            result = run_demo_method(function, algorithm, 10)
            histories[function, algorithm] = result["history"]
            finishes[function, algorithm] = result["best_x"], result["best_fitness"]
            print(f"{label:<23} {result['best_fitness']:>12.5g} {result['evaluations']:>10,}")
    return histories, finishes


def landscape_finishes():
    """Run the same four methods in 2D so the best points can be plotted directly."""
    finishes = {}
    for function in PROBLEMS:
        for algorithm in METHODS:
            result = run_demo_method(function, algorithm, 2)
            finishes[function, algorithm] = (result["best_x"], result["best_fitness"])
    return finishes


def saved_benchmark(csv_path):
    # The real results: medians of the saved 30-run study at 30D
    with csv_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    print("\nSAVED BENCHMARK | 30 dimensions, seeds 0-29, 300,000 calls per method")
    print("The table shows the median of 30 final best scores per method.")
    print(f"{'Method':<23}" + "".join(f"{name.title():>13}" for name in PROBLEMS))
    medians = {
        (function, algorithm): median(float(row["best_fitness"]) for row in rows
                                      if row["dim"] == "30" and row["function"] == function
                                      and row["algorithm"] == algorithm)
        for function in PROBLEMS for algorithm in METHODS
    }
    for algorithm, label in METHODS.items():
        scores = [medians[function, algorithm] for function in PROBLEMS]
        print(f"{label:<23}" + "".join(f"{score:>13.5g}" for score in scores))

    hits = sum(float(row["best_fitness"]) < TARGET for row in rows)
    print(f"Target below {TARGET:g}: {hits:,} hits across {len(rows):,} saved main-study runs.")
    print(f"Source: {csv_path}")
    return medians


def open_demo(path):
    # Open the demo page in Edge app mode on Windows, with the default browser as a fallback.
    url = path.as_uri()
    if os.name == "nt":
        program_files = os.environ.get("ProgramFiles(x86)") or os.environ.get("ProgramFiles")
        if program_files:
            edge = Path(program_files) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
            if edge.is_file():
                subprocess.Popen([str(edge), f"--app={url}"])
                return
    if not webbrowser.open(url):
        print("The demo page could not be opened automatically. Its path is printed above.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-open", action="store_true", help="build the visual demo without opening it")
    args = parser.parse_args(argv)
    csv_path = MAIN_RESULTS / "runs.csv"
    plots = {name: MAIN_RESULTS / "figures" / f"convergence_{name}_d30.png" for name in PROBLEMS}
    missing = [str(path) for path in (csv_path, *plots.values()) if not path.is_file()]
    if missing:
        parser.exit(1, "Missing saved demo evidence:\n" + "\n".join(missing) + "\n")

    from experiments.demo_visuals import write_demo_page
    from experiments.demo_assessment import assessment_sections

    histories, live_finishes = live_comparison()
    medians = saved_benchmark(csv_path)
    print("Running the two-variable landscape comparisons.", flush=True)
    finishes = landscape_finishes()
    page = MAIN_RESULTS / "demo.html"
    assessment = assessment_sections(MAIN_RESULTS, METHODS)
    write_demo_page(page, PROBLEMS, METHODS, histories, medians, plots, finishes, live_finishes, assessment)
    print(f"Visual demo: {page}", flush=True)
    if not args.no_open:
        try:
            open_demo(page)
        except OSError as error:
            print(f"The demo page could not be opened automatically: {error}")


if __name__ == "__main__":
    main()
