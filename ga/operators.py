"""GA operators for a real-valued representation.

Every operator takes the rng as an argument, so a run is reproducible from its seed.
"""

import numpy as np


def init_population(rng, size, dim, lower, upper):
    """Each individual is a vector of dim real numbers drawn uniformly within the bounds."""
    return rng.uniform(lower, upper, size=(size, dim))


def tournament(rng, population, fitness, tournament_size):
    """Pick tournament_size individuals at random. The best two become the parents.

    Fitness is minimised, so "best" means lowest fitness.
    """
    picked = rng.choice(len(population), size=tournament_size, replace=False)
    ranked = picked[np.argsort(fitness[picked])]
    return population[ranked[0]].copy(), population[ranked[1]].copy()


def crossover(rng, parent_a, parent_b, crossover_rate):
    """Single-point crossover: cut both parents at the same random point and swap the tails.

    If crossover doesn't happen, or there is only one gene, the children are copies of the parents.
    """
    child_a, child_b = parent_a.copy(), parent_b.copy()
    dim = len(parent_a)
    if dim > 1 and rng.random() < crossover_rate:
        # Cut between genes 1 and dim-1, so each child always gets something from both parents
        cut = rng.integers(1, dim)
        child_a[cut:] = parent_b[cut:]
        child_b[cut:] = parent_a[cut:]
    return child_a, child_b


def mutate(rng, individual, mutation_rate, step, lower, upper):
    """Gaussian mutation: each gene gets noise with probability mutation_rate.

    step is the standard deviation as a fraction of the search range.
    Mutated genes are clipped back inside the bounds.
    """
    child = individual.copy()
    mask = rng.random(len(child)) < mutation_rate
    sigma = step * (upper - lower)
    child[mask] += rng.normal(0.0, sigma, size=mask.sum())
    return np.clip(child, lower, upper)


def mutation_step(settings, evals_used, max_evals):
    """Current mutation step as a fraction of the range.

    Fixed: always mutation_step.
    Adaptive: falls linearly from mutation_step to final_mutation_step as the budget is used,
    so the search explores widely early on and fine-tunes near the end.
    """
    start = settings["mutation_step"]
    if not settings["adaptive_mutation"]:
        return start
    progress = min(evals_used / max_evals, 1.0)
    return start + (settings["final_mutation_step"] - start) * progress
