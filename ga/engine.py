"""Generational GA with elitism, following the shared optimiser interface."""

import numpy as np

from ga.operators import crossover, init_population, mutate, mutation_step, tournament
from ga.settings import SETTINGS


def run_ga(fitness_fn, dim, lower, upper, seed, max_evals, settings=None, on_generation=None):
    """Minimise fitness_fn over [lower, upper]^dim.

    settings overrides any SETTINGS keys, e.g. {"adaptive_mutation": False} for the ablation.
    Every fitness evaluation counts towards max_evals, and the run never goes over it.
    on_generation, if given, is called as on_generation(population, fitness, step, evals)
    after every generation. It only watches the run (used by experiments.animate).
    """
    # Start from the defaults, then apply any overrides (e.g. the fixed-step ablation)
    s = {**SETTINGS, **(settings or {})}
    # With no room for children the loop would never use the budget and never end
    if s["elitism"] >= s["population_size"]:
        raise ValueError("elitism must be smaller than population_size")
    # One seeded generator for the whole run, so the same seed always gives the same result
    rng = np.random.default_rng(seed)

    # Initial population. Smaller than population_size only if the budget is tiny.
    size = min(s["population_size"], max_evals)
    population = init_population(rng, size, dim, lower, upper)
    fitness = np.array([float(fitness_fn(x)) for x in population])
    evals = size  # every call to fitness_fn is counted against the budget

    # Track the best ever seen, not just the best in the current population
    best_index = np.argmin(fitness)
    best_x, best_fitness = population[best_index].copy(), fitness[best_index]
    history = {"evals": [evals], "best": [best_fitness]}  # used for the convergence plots
    if on_generation:
        on_generation(population, fitness, mutation_step(s, evals, max_evals), evals)

    # Keep going until the budget is spent or we're close enough to 0 to count as solved
    while evals < max_evals and best_fitness >= s["target_fitness"]:
        # Elitism: the best individuals go into the next generation unchanged (no re-evaluation)
        elite = np.argsort(fitness)[: s["elitism"]]
        new_population = [population[i].copy() for i in elite]
        new_fitness = [float(fitness[i]) for i in elite]

        # This is our enhancement: the step size depends on how much budget is used so far
        step = mutation_step(s, evals, max_evals)
        # Normally 98 children. Fewer on the last generation so we never go over the budget.
        n_children = min(s["population_size"] - len(elite), max_evals - evals)
        children = []
        while len(children) < n_children:
            parent_a, parent_b = tournament(rng, population, fitness, s["tournament_size"])
            for child in crossover(rng, parent_a, parent_b, s["crossover_rate"]):
                children.append(mutate(rng, child, s["mutation_rate"], step, lower, upper))
        children = children[:n_children]  # crossover makes pairs, so drop a spare child

        # Score the children. Only these cost calls, the elites keep their old score.
        for child in children:
            new_population.append(child)
            new_fitness.append(float(fitness_fn(child)))
        evals += len(children)

        # Generational replacement: the new population replaces the old one entirely
        population = np.array(new_population)
        fitness = np.array(new_fitness)

        # Update the best so far and log it once per generation
        best_index = np.argmin(fitness)
        if fitness[best_index] < best_fitness:
            best_x, best_fitness = population[best_index].copy(), fitness[best_index]
        history["evals"].append(evals)
        history["best"].append(best_fitness)
        if on_generation:
            on_generation(population, fitness, step, evals)

    # Same return shape as the baselines, so the runner can treat every method the same way
    return {
        "best_x": best_x,
        "best_fitness": float(best_fitness),
        "evaluations": evals,
        "history": history,
        "seed": seed,
    }
