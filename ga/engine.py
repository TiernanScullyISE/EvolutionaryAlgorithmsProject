"""Generational GA with elitism, following the shared optimiser interface."""

import numpy as np

from ga.operators import crossover, init_population, mutate, mutation_step, tournament
from ga.settings import SETTINGS


def run_ga(fitness_fn, dim, lower, upper, seed, max_evals, settings=None):
    """Minimise fitness_fn over [lower, upper]^dim.

    settings overrides any SETTINGS keys, e.g. {"adaptive_mutation": False} for the ablation.
    Every fitness evaluation counts towards max_evals, and the run never goes over it.
    """
    s = {**SETTINGS, **(settings or {})}
    # With no room for children the loop would never use the budget and never end
    if s["elitism"] >= s["population_size"]:
        raise ValueError("elitism must be smaller than population_size")
    rng = np.random.default_rng(seed)

    # Initial population. Smaller than population_size only if the budget is tiny.
    size = min(s["population_size"], max_evals)
    population = init_population(rng, size, dim, lower, upper)
    fitness = np.array([float(fitness_fn(x)) for x in population])
    evals = size

    best_index = np.argmin(fitness)
    best_x, best_fitness = population[best_index].copy(), fitness[best_index]
    history = {"evals": [evals], "best": [best_fitness]}

    while evals < max_evals and best_fitness >= s["target_fitness"]:
        # Elitism: the best individuals go into the next generation unchanged (no re-evaluation)
        elite = np.argsort(fitness)[: s["elitism"]]
        new_population = [population[i].copy() for i in elite]
        new_fitness = [float(fitness[i]) for i in elite]

        # Breed children until the population is full or the budget runs out
        step = mutation_step(s, evals, max_evals)
        n_children = min(s["population_size"] - len(elite), max_evals - evals)
        children = []
        while len(children) < n_children:
            parent_a, parent_b = tournament(rng, population, fitness, s["tournament_size"])
            for child in crossover(rng, parent_a, parent_b, s["crossover_rate"]):
                children.append(mutate(rng, child, s["mutation_rate"], step, lower, upper))
        children = children[:n_children]  # crossover makes pairs, so drop a spare child

        for child in children:
            new_population.append(child)
            new_fitness.append(float(fitness_fn(child)))
        evals += len(children)

        # Generational replacement: the new population replaces the old one entirely
        population = np.array(new_population)
        fitness = np.array(new_fitness)

        best_index = np.argmin(fitness)
        if fitness[best_index] < best_fitness:
            best_x, best_fitness = population[best_index].copy(), fitness[best_index]
        history["evals"].append(evals)
        history["best"].append(best_fitness)

    return {
        "best_x": best_x,
        "best_fitness": float(best_fitness),
        "evaluations": evals,
        "history": history,
        "seed": seed,
    }
