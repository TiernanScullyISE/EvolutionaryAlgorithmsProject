"""Uniform random search with an evaluation budget."""

import numpy as np


def run_random_search(fitness_fn, dim, lower, upper, seed, max_evals):
    """Evaluate independent uniform samples and retain the best."""
    if max_evals < 1:
        raise ValueError("max_evals must be at least 1")

    rng = np.random.default_rng(seed)  # same seeds as the GA, so runs can be paired
    best_x = rng.uniform(lower, upper, size=dim)
    best_fitness = float(fitness_fn(best_x))
    history = {"evals": [1], "best": [best_fitness]}

    # One fresh random point per call. It never learns from earlier points, which is the point.
    for evaluations in range(2, max_evals + 1):
        candidate = rng.uniform(lower, upper, size=dim)
        fitness = float(fitness_fn(candidate))
        improved = fitness < best_fitness
        if improved:
            best_x, best_fitness = candidate, fitness
        # Log on every improvement and every 100 calls, enough for the convergence graph
        if improved or evaluations % 100 == 0 or evaluations == max_evals:
            history["evals"].append(evaluations)
            history["best"].append(best_fitness)

    return {
        "best_x": best_x,
        "best_fitness": best_fitness,
        "evaluations": int(max_evals),
        "history": history,
        "seed": seed,
    }
