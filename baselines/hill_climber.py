"""Gaussian hill climbing with an evaluation budget."""

import numpy as np


def run_hill_climber(fitness_fn, dim, lower, upper, seed, max_evals):
    """Start uniformly and accept only strictly improving neighbours."""
    if max_evals < 1:
        raise ValueError("max_evals must be at least 1")

    rng = np.random.default_rng(seed)
    # Use the GA's initial mutation scale as the fixed step per coordinate.
    sigma = 0.1 * (upper - lower)
    best_x = rng.uniform(lower, upper, size=dim)
    best_fitness = float(fitness_fn(best_x))
    history = {"evals": [1], "best": [best_fitness]}

    for evaluations in range(2, max_evals + 1):
        # Nudge every coordinate at once (the GA only nudges about 5% of them)
        candidate = best_x + rng.normal(0.0, sigma, size=dim)
        candidate = np.clip(candidate, lower, upper)
        fitness = float(fitness_fn(candidate))
        # Strictly better only. Equal or worse moves are thrown away.
        improved = fitness < best_fitness
        if improved:
            best_x, best_fitness = candidate, fitness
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
