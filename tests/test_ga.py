import numpy as np

from ga.engine import run_ga
from ga.operators import crossover, init_population, mutate, mutation_step, tournament
from ga.settings import SETTINGS


def sphere(x):
    # Inline copy so these tests don't depend on Tiernan's benchmarks module
    return float(np.sum(x**2))


def test_init_population_within_bounds():
    rng = np.random.default_rng(0)
    pop = init_population(rng, 200, 10, -5.12, 5.12)
    assert pop.shape == (200, 10)
    assert pop.min() >= -5.12 and pop.max() <= 5.12


def test_mutation_stays_within_bounds():
    rng = np.random.default_rng(0)
    # Start on the upper bound with a huge step, so clipping must kick in
    x = np.full(50, 1.0)
    for _ in range(100):
        x = mutate(rng, x, mutation_rate=1.0, step=5.0, lower=-1.0, upper=1.0)
        assert x.min() >= -1.0 and x.max() <= 1.0


def test_tournament_returns_two_best():
    rng = np.random.default_rng(0)
    population = np.arange(10, dtype=float).reshape(10, 1)
    fitness = np.arange(10, dtype=float)
    # Tournament over the whole population must pick fitness 0 and 1, in that order
    a, b = tournament(rng, population, fitness, tournament_size=10)
    assert a[0] == 0 and b[0] == 1


def test_tournament_parents_are_best_of_sample():
    rng = np.random.default_rng(1)
    population = rng.uniform(-1, 1, size=(30, 3))
    fitness = rng.random(30)
    for _ in range(50):
        a, b = tournament(rng, population, fitness, tournament_size=3)
        fa = fitness[np.where((population == a).all(axis=1))[0][0]]
        fb = fitness[np.where((population == b).all(axis=1))[0][0]]
        assert fa <= fb  # first parent is the winner


def test_crossover_swaps_tails():
    rng = np.random.default_rng(0)
    a, b = np.zeros(8), np.ones(8)
    child_a, child_b = crossover(rng, a, b, crossover_rate=1.0)
    cut = int(np.argmax(child_a != a))  # first gene that came from b
    assert 1 <= cut <= 7
    assert np.all(child_a[:cut] == 0) and np.all(child_a[cut:] == 1)
    assert np.all(child_b[:cut] == 1) and np.all(child_b[cut:] == 0)


def test_crossover_rate_zero_copies_parents():
    rng = np.random.default_rng(0)
    a, b = np.zeros(8), np.ones(8)
    child_a, child_b = crossover(rng, a, b, crossover_rate=0.0)
    assert np.array_equal(child_a, a) and np.array_equal(child_b, b)


def test_mutation_rate_zero_changes_nothing():
    rng = np.random.default_rng(0)
    x = rng.uniform(-5, 5, size=20)
    assert np.array_equal(mutate(rng, x, 0.0, 0.1, -5, 5), x)


def test_mutation_step_fixed_and_adaptive():
    fixed = {**SETTINGS, "adaptive_mutation": False}
    assert mutation_step(fixed, 500, 1000) == 0.1
    adaptive = {**SETTINGS, "adaptive_mutation": True}
    assert mutation_step(adaptive, 0, 1000) == 0.1
    assert np.isclose(mutation_step(adaptive, 1000, 1000), 0.0001)
    assert np.isclose(mutation_step(adaptive, 500, 1000), (0.1 + 0.0001) / 2)


def test_same_seed_gives_same_result():
    r1 = run_ga(sphere, 5, -100, 100, seed=42, max_evals=2000)
    r2 = run_ga(sphere, 5, -100, 100, seed=42, max_evals=2000)
    assert np.array_equal(r1["best_x"], r2["best_x"])
    assert r1["history"] == r2["history"]


def test_respects_budget_and_interface():
    r = run_ga(sphere, 5, -100, 100, seed=1, max_evals=1050)
    assert r["evaluations"] == 1050  # 1050 isn't a whole number of generations
    assert set(r) == {"best_x", "best_fitness", "evaluations", "history", "seed"}
    assert r["history"]["evals"][-1] == r["evaluations"]
    # Best-so-far never gets worse
    assert all(a >= b for a, b in zip(r["history"]["best"], r["history"]["best"][1:]))


def test_ga_improves_on_sphere():
    r = run_ga(sphere, 10, -100, 100, seed=0, max_evals=20000)
    first_best = r["history"]["best"][0]
    assert r["best_fitness"] < first_best / 100


def test_stops_at_target_fitness():
    r = run_ga(sphere, 2, -1, 1, seed=0, max_evals=100000, settings={"target_fitness": 1e-2})
    assert r["best_fitness"] < 1e-2
    assert r["evaluations"] < 100000


def test_rejects_elitism_that_fills_population():
    import pytest
    with pytest.raises(ValueError):
        run_ga(sphere, 2, -1, 1, seed=0, max_evals=1000, settings={"population_size": 2, "elitism": 2})
