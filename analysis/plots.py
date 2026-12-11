"""Convergence curves and final-fitness box plots, saved as PNGs for the slides and report."""

import gzip
import json

import matplotlib

matplotlib.use("Agg")  # write files only, no window
import matplotlib.pyplot as plt
import numpy as np

# Fixed colour per algorithm, so the same algorithm looks the same in every figure.
# Line style is a second cue, so the figures still read in greyscale or for colour-blind viewers.
STYLE = {
    "ga": {"color": "#257de0", "linestyle": "-", "label": "GA (shrinking step)"},
    "ga_fixed": {"color": "#f47230", "linestyle": "--", "label": "GA (fixed step)"},
    "hill_climber": {"color": "#00b894", "linestyle": "-.", "label": "Hill climber"},
    "random_search": {"color": "#f2a600", "linestyle": ":", "label": "Random search"},
}
ORDER = ["ga", "ga_fixed", "hill_climber", "random_search"]
# Two-line tick labels so four boxes fit side by side without overlapping
SHORT = {"ga": "GA\nshrinking", "ga_fixed": "GA\nfixed", "hill_climber": "Hill\nclimber",
         "random_search": "Random\nsearch"}
TEXT = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"


def load_histories(path):
    # The best-so-far curves the runner saved, keyed "algorithm|function|dim|seed"
    with gzip.open(path, "rt") as f:
        return json.load(f)


def best_at(history, grid):
    """Best-so-far at each grid point, carrying the last recorded value forward.

    Algorithms record at different points (the GA once per generation, the baselines on
    improvement or every 100 evaluations), so curves are put on a shared grid before
    taking medians across seeds.
    """
    evals = np.asarray(history["evals"])
    best = np.asarray(history["best"])
    index = np.searchsorted(evals, grid, side="right") - 1
    values = best[np.clip(index, 0, None)]
    values[index < 0] = np.nan  # before the first recorded evaluation
    return values


def style_axes(ax):
    ax.set_facecolor("white")
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(MUTED)
    ax.tick_params(colors=MUTED, labelsize=9)


def convergence_plot(histories, runs, function, dim, path, points=200, figsize=(6.4, 4.0)):
    """Median best-so-far vs evaluations, with the interquartile range shaded, log y-axis.

    A smaller figsize makes the text relatively larger, e.g. for slides.
    """
    subset = runs[(runs["function"] == function) & (runs["dim"] == dim)]
    max_evals = int(subset["max_evals"].max())
    keys = [f"{r.algorithm}|{function}|{dim}|{r.seed}" for r in subset.itertuples()]
    # Start where every algorithm has a value (the GA's first record is after its initial population)
    start = max(histories[k]["evals"][0] for k in keys)
    grid = np.linspace(start, max_evals, points)
    n_runs = subset.groupby("algorithm")["seed"].count().max()

    fig, ax = plt.subplots(figsize=figsize, dpi=150)
    style_axes(ax)
    for algorithm in ORDER:
        seeds = subset.loc[subset["algorithm"] == algorithm, "seed"]
        if seeds.empty:
            continue
        curves = np.array([best_at(histories[f"{algorithm}|{function}|{dim}|{s}"], grid)
                           for s in seeds])
        # Floor at a tiny positive value so a perfect 0 can still be drawn on a log axis
        curves = np.maximum(curves, 1e-300)
        # Median line, with the middle 50% of runs shaded around it
        median = np.nanmedian(curves, axis=0)
        low, high = np.nanpercentile(curves, [25, 75], axis=0)
        style = STYLE[algorithm]
        ax.fill_between(grid, low, high, color=style["color"], alpha=0.15, linewidth=0)
        ax.plot(grid, median, color=style["color"], linestyle=style["linestyle"],
                linewidth=2, label=style["label"])
    ax.set_yscale("log")
    ax.set_xlabel("Fitness evaluations", color=TEXT)
    ax.set_ylabel("Best fitness so far (log)", color=TEXT)
    ax.set_title(f"{function.capitalize()}, D = {dim}: median of {n_runs} runs, IQR shaded",
                 color=TEXT, fontsize=11, loc="left")
    ax.legend(frameon=False, fontsize=9, labelcolor=TEXT)
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def final_boxplot(runs, dim, path, figsize=None, legend=False):
    """Final fitness of every run, one panel per function, so spread and outliers are visible.

    legend=True swaps the per-panel tick labels for one shared legend (narrow panels, e.g. slides).
    """
    subset = runs[runs["dim"] == dim]
    functions = sorted(subset["function"].unique())
    fig, axes = plt.subplots(1, len(functions), figsize=figsize or (3.0 * len(functions), 3.8), dpi=150)
    for ax, function in zip(np.atleast_1d(axes), functions):
        style_axes(ax)
        present = [a for a in ORDER if a in set(subset["algorithm"])]
        data = [subset[(subset["function"] == function) & (subset["algorithm"] == a)]["best_fitness"]
                .clip(lower=1e-300) for a in present]
        box = ax.boxplot(data, patch_artist=True, widths=0.6,
                         medianprops={"color": TEXT, "linewidth": 1.5},
                         flierprops={"markersize": 3, "markeredgecolor": MUTED})
        for patch, algorithm in zip(box["boxes"], present):
            patch.set_facecolor(STYLE[algorithm]["color"])
            patch.set_alpha(0.8)
            patch.set_edgecolor("white")
        ax.set_yscale("log")
        ax.set_xticks(range(1, len(present) + 1))
        ax.set_xticklabels([] if legend else [SHORT[a] for a in present], fontsize=8)
        ax.set_title(function.capitalize(), color=TEXT, fontsize=10)
    fig.suptitle(f"Final best fitness after the full budget, D = {dim} (log scale, lower is better)",
                 color=TEXT, fontsize=11, x=0.01, ha="left")
    if legend:
        handles = [plt.Rectangle((0, 0), 1, 1, color=STYLE[a]["color"], alpha=0.8) for a in present]
        fig.legend(handles, [STYLE[a]["label"] for a in present], loc="lower center",
                   ncol=len(present), frameon=False, fontsize=10, labelcolor=TEXT)
        fig.tight_layout(rect=(0, 0.08, 1, 1))
    else:
        fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)
