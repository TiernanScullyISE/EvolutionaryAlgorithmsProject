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
    # Grab 3 different individuals, then sort just those 3 by score (lowest first)
    picked = rng.choice(len(population), size=tournament_size, replace=False)
    ranked = picked[np.argsort(fitness[picked])]
    # .copy() so changing a child later can't change the parent still in the population
    return population[ranked[0]].copy(), population[ranked[1]].copy()


def crossover(rng, parent_a, parent_b, crossover_rate):
    """Single-point crossover: cut both parents at the same random point and swap the tails.

    If crossover doesn't happen, or there is only one gene, the children are copies of the parents.
    """
    child_a, child_b = parent_a.copy(), parent_b.copy()
    dim = len(parent_a)
    # 90% of the time we cross over, the other 10% the kids are straight copies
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
    # mask is True for each gene that gets mutated (about 5% of them)
    mask = rng.random(len(child)) < mutation_rate
    # Scale the step to the function's range, so 0.1 means 10% of the range on any function
    sigma = step * (upper - lower)
    child[mask] += rng.normal(0.0, sigma, size=mask.sum())
    # Anything pushed outside the bounds is pulled back onto the edge
    return np.clip(child, lower, upper)


def mutation_step(settings, evals_used, max_evals):
    """Current mutation step as a fraction of the range.

    The fixed step stays at mutation_step. The shrinking step moves linearly from
    mutation_step towards final_mutation_step as the evaluation budget is used.
    """
    start = settings["mutation_step"]
    if not settings["adaptive_mutation"]:
        return start
    # progress goes from 0 (start) to 1 (budget used up), so the step slides in a straight line
    progress = min(evals_used / max_evals, 1.0)
    return start + (settings["final_mutation_step"] - start) * progress
