"""Animate the GA population on a 2D benchmark, shrinking step next to fixed step.

Each frame is one generation. Dots are the 100 individuals, the star is the best
so far, and the dashed circle shows the mutation step (sigma) around the best.
Both GAs use the same seed and budget; only the mutation step differs.

Usage:
    python3 -m experiments.animate                       # Rastrigin, opens a window
    python3 -m experiments.animate --function ackley
    python3 -m experiments.animate --function all          # all five benchmarks at once
    python3 -m experiments.animate --save ga.gif         # write a GIF instead
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Circle

from benchmarks.functions import BENCHMARKS
from ga.engine import run_ga


def record_run(fn, lower, upper, seed, max_evals, adaptive):
    """Run the GA in 2D and keep a copy of every generation."""
    frames = []

    def watch(population, fitness, step, evals):
        frames.append({
            "population": population.copy(),
            "best": population[np.argmin(fitness)].copy(),
            "best_fitness": float(np.min(fitness)),
            "sigma": step * (upper - lower),
            "step": step,
            "evals": evals,
        })

    # target_fitness 0 keeps it running for the whole budget so both panels last as long
    run_ga(fn, 2, lower, upper, seed, max_evals,
           settings={"adaptive_mutation": adaptive, "target_fitness": 0.0},
           on_generation=watch)
    return frames


# Where each function's true minimum is (Rosenbrock's is at all ones, the rest at the origin)
MINIMUM = {"rosenbrock": (1.0, 1.0)}
OURS, FIXED = "ours (shrinking)", "fixed step"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--function", default="rastrigin", choices=sorted(BENCHMARKS) + ["all"],
                        help="one benchmark, or 'all' for every benchmark at once")
    parser.add_argument("--generations", type=int, default=80)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--save", metavar="FILE.gif", help="save a GIF instead of opening a window")
    args = parser.parse_args(argv)

    functions = list(BENCHMARKS) if args.function == "all" else [args.function]
    max_evals = 100 + 98 * args.generations   # first population, then 98 children per generation

    many = len(functions) > 1
    if many:
        # One column per function: ours on top, fixed step underneath
        fig, axes = plt.subplots(2, len(functions), figsize=(2.9 * len(functions) + 0.4, 6.7), squeeze=False)
        where = "Top: ours (shrinking step). Bottom: fixed step."
    else:
        # A single function: ours on the left, fixed step on the right
        fig, axes = plt.subplots(1, 2, figsize=(12, 6.4), squeeze=False)
        where = "Left: ours (shrinking step). Right: fixed step."
    fig.suptitle(f"The GA population in 2D, one frame per generation. {where} "
                 "White + is the true minimum.", fontsize=11)

    panels = []
    for col, name in enumerate(functions):
        problem = BENCHMARKS[name]
        fn, lower, upper = problem["fn"], problem["lower"], problem["upper"]

        # Background: the landscape, darker is lower (better). log1p so huge values
        # (Rosenbrock goes into the millions) don't wash out the interesting part.
        grid = np.linspace(lower, upper, 250)
        gz = np.log1p(np.array([[fn(np.array([x, y])) for x in grid] for y in grid]))

        for row, (label, adaptive) in enumerate(((OURS, True), (FIXED, False))):
            frames = record_run(fn, lower, upper, args.seed, max_evals, adaptive)
            ax = axes[row][col] if many else axes[0][row]
            ax.imshow(gz, extent=(lower, upper, lower, upper), origin="lower", cmap="viridis", alpha=0.9)
            ax.plot(*MINIMUM.get(name, (0.0, 0.0)), "w+", markersize=12, markeredgewidth=2)
            dots = ax.scatter([], [], s=10 if many else 14,
                              c="white", edgecolors="black", linewidths=0.4)
            best = ax.scatter([], [], s=120, marker="*", c="red", edgecolors="black", zorder=3)
            circle = Circle((0, 0), 0, fill=False, color="red", linestyle="--", linewidth=1.3)
            ax.add_patch(circle)
            ax.set_xlim(lower, upper)
            ax.set_ylim(lower, upper)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
            title = ax.set_title("", fontsize=9)
            panels.append((f"{name.title()}, {label}", frames, dots, best, circle, title))

    n_frames = max(len(p[1]) for p in panels)

    def draw(i):
        changed = []
        for name, frames, dots, best, circle, title in panels:
            g = min(i, len(frames) - 1)
            f = frames[g]
            dots.set_offsets(f["population"])
            best.set_offsets([f["best"]])
            circle.center = tuple(f["best"])
            circle.set_radius(f["sigma"])
            title.set_text(f"{name}\ngen {g}  step {f['step']:.4f}  best {f['best_fitness']:.3g}")
            changed += [dots, best, circle, title]
        return changed

    animation = FuncAnimation(fig, draw, frames=n_frames, interval=200, repeat=True, repeat_delay=1500)
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=2.5)
    if args.save:
        animation.save(args.save, writer=PillowWriter(fps=7))
        print(f"Saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
