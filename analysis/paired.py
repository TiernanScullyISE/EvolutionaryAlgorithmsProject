"""Reproduce the seed-paired comparisons used in the test report."""

import argparse
from pathlib import Path

import pandas as pd
from scipy.stats import binomtest, wilcoxon

from analysis.stats import holm, load_runs


# (family, method, compared against, test). Holm is applied within each family.
COMPARISONS = {
    "main": (
        ("baseline", "ga", "random_search", "sign"),
        ("baseline", "ga", "hill_climber", "sign"),
        ("ablation", "ga", "ga_fixed", "signed-rank"),
    ),
    "sensitivity": (
        ("starting step", "ga_step_0.05", "ga_step_0.10", "signed-rank"),
        ("starting step", "ga_step_0.20", "ga_step_0.10", "signed-rank"),
    ),
}


def paired_results(runs, comparisons):
    rows = []
    for (function, dim, budget), group in runs.groupby(["function", "dim", "max_evals"]):
        # One row per seed, one column per method, so each row is a matched pair
        scores = group.pivot(index="seed", columns="algorithm", values="best_fitness")
        for family, method, reference, test in comparisons:
            pair = scores[[method, reference]]
            if pair.isna().any().any():
                raise ValueError(f"Incomplete seed pairs for {function}, D={dim}, budget={budget}")
            # Negative difference means the method scored lower (better) on that seed
            diff = pair[method] - pair[reference]
            wins = int((diff < 0).sum())
            losses = int((diff > 0).sum())
            if wins + losses == 0:
                p = 1.0
            elif test == "sign":
                # Sign test: is this many wins out of the pairs more than a coin flip would give?
                p = binomtest(wins, wins + losses).pvalue
            else:
                # Signed-rank: like the sign test, but bigger wins count for more
                p = wilcoxon(diff, zero_method="wilcox", method="auto").pvalue
            rows.append({
                "family": family, "function": function, "dim": dim, "max_evals": budget,
                "method": method, "reference": reference, "test": test, "pairs": len(diff),
                "wins": wins, "ties": len(diff) - wins - losses, "losses": losses,
                "median_difference": diff.median(), "p_value": p,
            })
    results = pd.DataFrame(rows)
    results["p_holm"] = results.groupby("family")["p_value"].transform(holm)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=COMPARISONS, default="main")
    parser.add_argument("--results", type=Path, default=Path("results"))
    args = parser.parse_args()
    folder = args.results / args.suite
    results = paired_results(load_runs(folder / "runs.csv"), COMPARISONS[args.suite])
    output = folder / "paired.csv"
    results.to_csv(output, index=False)
    print(f"Saved {len(results)} paired comparisons to {output}")


if __name__ == "__main__":
    main()
