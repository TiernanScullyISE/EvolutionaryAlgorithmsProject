"""Default GA settings. Based on the Week 1 slides, adapted to real values.

The slide defaults (population 500, 50 generations) are swapped for a smaller
population and an evaluation budget, so the GA, random search and the hill
climber all get the same number of fitness evaluations.
"""

SETTINGS = {
    "population_size": 100,
    "tournament_size": 3,
    "crossover_rate": 0.9,
    "mutation_rate": 0.05,           # chance that each gene is mutated
    "mutation_step": 0.1,            # Gaussian sigma as a fraction of (upper - lower)
    "final_mutation_step": 0.0001,   # endpoint of the shrinking step as a fraction of the range
    "adaptive_mutation": True,       # shrink the step linearly as the evaluation budget is used
    "elitism": 2,                    # best individuals copied unchanged each generation
    "target_fitness": 1e-8,          # stop early once best fitness is below this
}
