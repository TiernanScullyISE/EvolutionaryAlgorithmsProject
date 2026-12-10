"""Animate the GA population on a 2D benchmark, shrinking step next to fixed step.

Each frame is one generation. Dots are the 100 individuals, the star is the best
so far, and the dashed circle shows the mutation step (sigma) around the best.
Both GAs use the same seed and budget; only the mutation step differs.

Usage:
    python3 -m experiments.animate                       # Rastrigin, opens a window
    python3 -m experiments.animate --function ackley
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


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--function", default="rastrigin", choices=sorted(BENCHMARKS))
    parser.add_argument("--generations", type=int, default=80)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--save", metavar="FILE.gif", help="save a GIF instead of opening a window")
    args = parser.parse_args(argv)

    problem = BENCHMARKS[args.function]
    fn, lower, upper = problem["fn"], problem["lower"], problem["upper"]
    max_evals = 100 + 98 * args.generations   # first population, then 98 children per generation

    runs = {
        "GA, shrinking step (ours)": record_run(fn, lower, upper, args.seed, max_evals, True),
        "GA, fixed step": record_run(fn, lower, upper, args.seed, max_evals, False),
    }
    n_frames = max(len(frames) for frames in runs.values())

    # Background: the function's landscape, darker is lower (better)
    grid = np.linspace(lower, upper, 300)
    gz = np.array([[fn(np.array([x, y])) for x in grid] for y in grid])

    fig, axes = plt.subplots(1, 2, figsize=(12, 6.2))
    fig.suptitle(f"{args.function.title()} in 2D: the GA population, one frame per generation "
                 f"(minimum at the centre)", fontsize=12)
    artists = []
    for ax, title in zip(axes, runs):
        ax.imshow(gz, extent=(lower, upper, lower, upper), origin="lower", cmap="viridis", alpha=0.9)
        ax.plot(0, 0, "w+", markersize=14, markeredgewidth=2)
        dots = ax.scatter([], [], s=14, c="white", edgecolors="black", linewidths=0.4)
        best = ax.scatter([], [], s=180, marker="*", c="red", edgecolors="black", zorder=3)
        circle = Circle((0, 0), 0, fill=False, color="red", linestyle="--", linewidth=1.5)
        ax.add_patch(circle)
        ax.set_xlim(lower, upper)
        ax.set_ylim(lower, upper)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        label = ax.set_title(title, fontsize=11)
        artists.append((title, dots, best, circle, label))

    def draw(i):
        changed = []
        for title, dots, best, circle, label in artists:
            frames = runs[title]
            f = frames[min(i, len(frames) - 1)]
            dots.set_offsets(f["population"])
            best.set_offsets([f["best"]])
            circle.center = tuple(f["best"])
            circle.set_radius(f["sigma"])
            label.set_text(f"{title}\ngeneration {min(i, len(frames) - 1)}   "
                           f"step {f['step']:.4f}   best {f['best_fitness']:.4g}")
            changed += [dots, best, circle, label]
        return changed

    animation = FuncAnimation(fig, draw, frames=n_frames, interval=200, repeat=True, repeat_delay=1500)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    if args.save:
        animation.save(args.save, writer=PillowWriter(fps=7))
        print(f"Saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
