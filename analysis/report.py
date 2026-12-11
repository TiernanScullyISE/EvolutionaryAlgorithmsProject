"""Turn a suite's raw results into tables and figures.

Usage:
    python3 -m analysis.report --suite main
    python3 -m analysis.report --suite yao

Writes into results/<suite>/: summary.csv, wilcoxon.csv, summary.md and figures/*.png
"""

import argparse
from pathlib import Path

from analysis.plots import convergence_plot, final_boxplot, load_histories
from analysis.stats import ALPHA, compare, load_runs, summary_table

# Mean ± SD from Yao, Liu & Lin (1999) Tables II-III, D = 30, 50 runs, as recorded in
# docs/literature_notes.md. Check against the paper before quoting.
YAO_PUBLISHED = {
    "sphere": {"FEP": (5.7e-4, 1.3e-4), "CEP": (2.2e-4, 5.9e-4)},
    "rosenbrock": {"FEP": (5.06, 5.87), "CEP": (6.17, 13.61)},
    "rastrigin": {"FEP": (0.046, 0.012), "CEP": (89.0, 23.1)},
    "ackley": {"FEP": (0.018, 0.0021), "CEP": (9.2, 2.8)},
    "griewank": {"FEP": (0.016, 0.022), "CEP": (0.086, 0.12)},
}


def fmt(x):
    return f"{x:.3g}"


def summary_markdown(summary, tests):
    lines = ["## Final fitness (lower is better)", "",
             "| Function | D | Algorithm | Best | Worst | Mean | Median | Std | Success |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in summary.itertuples():
        lines.append(f"| {r.function} | {r.dim} | {r.algorithm} | {fmt(r.best)} | {fmt(r.worst)} | "
                     f"{fmt(r.mean)} | {fmt(r.median)} | {fmt(r.std)} | {r.success_rate:.0%} |")
    if not tests.empty:
        lines += ["", f"## Wilcoxon rank-sum, Holm-adjusted, alpha = {ALPHA}", "",
                  "| Function | D | Algorithm | vs | Median | vs median | p (Holm) | Result |",
                  "|---|---|---|---|---|---|---|---|"]
        for r in tests.itertuples():
            lines.append(f"| {r.function} | {r.dim} | {r.algorithm} | {r.versus} | {fmt(r.median)} | "
                         f"{fmt(r.versus_median)} | {r.p_holm:.2g} | {r.result} |")
    return "\n".join(lines) + "\n"


def yao_markdown(summary):
    lines = ["## Comparison with Yao et al. (1999), D = 30, matched evaluation budget", "",
             "Our values: mean ± sample SD over 30 runs. Published: mean ± SD over 50 runs.", "",
             "| Function | Our GA (shrinking step) | Our GA (fixed step) | FEP (published) | CEP (published) |",
             "|---|---|---|---|---|"]
    for function, published in YAO_PUBLISHED.items():
        cells = []
        for algorithm in ("ga", "ga_fixed"):
            row = summary[(summary["function"] == function) & (summary["algorithm"] == algorithm)]
            cells.append("n/a" if row.empty else f"{fmt(row['mean'].iloc[0])} ± {fmt(row['std'].iloc[0])}")
        fep, cep = published["FEP"], published["CEP"]
        lines.append(f"| {function} | {cells[0]} | {cells[1]} | "
                     f"{fmt(fep[0])} ± {fmt(fep[1])} | {fmt(cep[0])} ± {fmt(cep[1])} |")
    lines += ["", "Published results give only mean and SD, so no significance test is possible "
              "against them. This is a descriptive comparison."]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Summarise a results suite.")
    parser.add_argument("--suite", default="main")
    parser.add_argument("--results", default="results")
    args = parser.parse_args(argv)

    folder = Path(args.results) / args.suite
    figures = folder / "figures"
    figures.mkdir(parents=True, exist_ok=True)

    # Raw runs in, summary table out (best, worst, mean, median per method)
    runs = load_runs(folder / "runs.csv")
    summary = summary_table(runs)
    summary.to_csv(folder / "summary.csv", index=False)

    # GA vs each baseline (does it beat simple search?) and GA vs fixed step (the ablation)
    others = [a for a in ("ga_fixed", "hill_climber", "random_search") if a in set(runs["algorithm"])]
    tests = compare(runs, "ga", others)
    tests.to_csv(folder / "wilcoxon.csv", index=False)

    text = summary_markdown(summary, tests)
    if args.suite == "yao":
        text += "\n" + yao_markdown(summary)
    (folder / "summary.md").write_text(text)

    # One convergence graph per function and size, and one box plot per size
    histories = load_histories(folder / "histories.json.gz")
    for (function, dim), _ in runs.groupby(["function", "dim"]):
        convergence_plot(histories, runs, function, dim, figures / f"convergence_{function}_d{dim}.png")
    for dim in sorted(runs["dim"].unique()):
        final_boxplot(runs, dim, figures / f"final_fitness_d{dim}.png")
    print(f"wrote {folder}/summary.csv, wilcoxon.csv, summary.md and {figures}/")


if __name__ == "__main__":
    main()
