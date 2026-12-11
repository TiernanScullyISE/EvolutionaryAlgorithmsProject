"""Summary statistics and significance tests over the runner's results/<suite>/runs.csv."""

import numpy as np
import pandas as pd
from scipy.stats import ranksums

ALPHA = 0.05


def load_runs(path):
    """Read runs.csv. evals_to_target is empty when the target was never reached."""
    runs = pd.read_csv(path)
    # The CSV stores True/False as text, so turn it back into real booleans
    runs["success"] = runs["success"].astype(str) == "True"
    return runs


def summary_table(runs):
    """Best, worst, mean, median, std of final fitness, plus success rate, per configuration."""
    # One row per function, size and method, summarising its 30 runs
    groups = runs.groupby(["function", "dim", "algorithm"])
    table = groups["best_fitness"].agg(
        runs="count", best="min", worst="max", mean="mean", median="median",
        std="std",  # sample standard deviation (ddof=1)
    )
    table["success_rate"] = groups["success"].mean()
    table["mean_evals_to_target"] = groups["evals_to_target"].mean()  # NaN when never reached
    return table.reset_index()


def holm(p_values):
    """Holm-Bonferroni adjusted p-values. Controls the chance of any false 'better than' claim
    across a whole family of tests, which matters when we run dozens of them."""
    p = np.asarray(p_values, dtype=float)
    # Smallest p first. The smallest gets multiplied by n, the next by n-1, and so on.
    order = np.argsort(p)
    adjusted = np.empty_like(p)
    running_max = 0.0
    for rank, i in enumerate(order):
        # running_max stops a later p-value ending up smaller than an earlier one
        running_max = max(running_max, (len(p) - rank) * p[i])
        adjusted[i] = min(running_max, 1.0)
    return adjusted


def compare(runs, algorithm, others):
    """Wilcoxon rank-sum test of algorithm vs each other algorithm, per function and dim.

    Two-sided test on the 30 final fitness values of each side. The winner is the side with
    the lower median, and the claim only counts when the Holm-adjusted p is below ALPHA.
    """
    rows = []
    for (function, dim), group in runs.groupby(["function", "dim"]):
        a = group.loc[group["algorithm"] == algorithm, "best_fitness"]
        for other in others:
            b = group.loc[group["algorithm"] == other, "best_fitness"]
            if a.empty or b.empty:
                continue
            # Unpaired test from the A1 plan. The paired tests are in analysis/paired.py.
            p = ranksums(a, b).pvalue
            rows.append({
                "function": function, "dim": dim, "algorithm": algorithm, "versus": other,
                "median": a.median(), "versus_median": b.median(), "p_value": p,
            })
    table = pd.DataFrame(rows)
    if table.empty:
        return table
    table["p_holm"] = holm(table["p_value"])
    lower = table["median"] < table["versus_median"]
    significant = table["p_holm"] < ALPHA
    table["result"] = np.where(~significant, "no significant difference",
                               np.where(lower, "better", "worse"))
    return table
