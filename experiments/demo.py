"""Run the interview demonstration and show the saved benchmark evidence."""

import argparse
import csv
import os
from pathlib import Path
from statistics import median
import subprocess
import webbrowser

from experiments.runner import TARGET, run_task


PROBLEMS = {
    "sphere": "smooth bowl",
    "rosenbrock": "narrow, curved valley",
    "rastrigin": "many local minima",
}
METHODS = {
    "ga": "GA, shrinking step",
    "ga_fixed": "GA, fixed step",
    "hill_climber": "Hill climber",
    "random_search": "Random search",
}
MAIN_RESULTS = Path(__file__).resolve().parents[1] / "results" / "main"


def live_comparison():
    # A quick live run: one seed, 10D, small budget, so it finishes in a few seconds
    print("LIVE DEMO | 10 dimensions, seed 0, 10,000 objective calls per method")
    print("Final best fitness is the lowest objective value seen. Lower is better.")
    print("The two GAs differ only in whether the Gaussian mutation step shrinks.")

    for function, landscape in PROBLEMS.items():
        print(f"\n{function.title()} ({landscape})", flush=True)
        print(f"{'Method':<23} {'Final best':>12} {'Calls':>10}")
        for algorithm, label in METHODS.items():
            row, _ = run_task({
                "suite": "demo", "function": function, "algorithm": algorithm,
                "dim": 10, "seed": 0, "max_evals": 10_000, "run_to_budget": True,
            })
            print(f"{label:<23} {row['best_fitness']:>12.5g} {row['evaluations']:>10,}")


def saved_benchmark(csv_path):
    # The real results: medians of the saved 30-run study at 30D
    with csv_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    print("\nSAVED BENCHMARK | 30 dimensions, seeds 0-29, 300,000 calls per method")
    print("The table shows the median of 30 final best scores per method.")
    print(f"{'Method':<23}" + "".join(f"{name.title():>13}" for name in PROBLEMS))
    for algorithm, label in METHODS.items():
        scores = [
            median(float(row["best_fitness"]) for row in rows
                   if row["dim"] == "30" and row["function"] == function
                   and row["algorithm"] == algorithm)
            for function in PROBLEMS
        ]
        print(f"{label:<23}" + "".join(f"{score:>13.5g}" for score in scores))

    hits = sum(float(row["best_fitness"]) < TARGET for row in rows)
    print(f"Target below {TARGET:g}: {hits:,} hits across {len(rows):,} saved main-study runs.")
    print("The Sphere plot tracks the median best-so-far. Shading shows the middle half of runs.")
    print(f"Source: {csv_path}")


def show_plot(path):
    # Open the convergence graph. Uses Edge in app mode on Windows, the default browser elsewhere.
    url = path.as_uri()
    if os.name == "nt":
        program_files = os.environ.get("ProgramFiles(x86)") or os.environ.get("ProgramFiles")
        if program_files:
            edge = Path(program_files) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
            if edge.is_file():
                subprocess.Popen([str(edge), f"--app={url}"])
                return
    if not webbrowser.open(url):
        print("The plot could not be opened automatically. Its path is printed above.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-open", action="store_true", help="print the plot path without opening it")
    args = parser.parse_args(argv)
    csv_path = MAIN_RESULTS / "runs.csv"
    plot = MAIN_RESULTS / "figures" / "convergence_sphere_d30.png"
    missing = [str(path) for path in (csv_path, plot) if not path.is_file()]
    if missing:
        parser.exit(1, "Missing saved demo evidence:\n" + "\n".join(missing) + "\n")

    live_comparison()
    saved_benchmark(csv_path)
    print(f"Plot: {plot}", flush=True)
    if not args.no_open:
        try:
            show_plot(plot)
        except OSError as error:
            print(f"The plot could not be opened automatically: {error}")


if __name__ == "__main__":
    main()
