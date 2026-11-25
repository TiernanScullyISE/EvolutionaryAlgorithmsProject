import numpy as np
import pytest

from baselines.hill_climber import run_hill_climber
from baselines.random_search import run_random_search


BASELINES = [run_random_search, run_hill_climber]


def sphere(x):
    return float(x @ x)


@pytest.mark.parametrize("optimiser", BASELINES)
def test_same_seed_reproduces_result_and_improves_on_sphere(optimiser):
    args = (sphere, 5, -100, 100, 42, 1000)
    first, second = optimiser(*args), optimiser(*args)

    np.testing.assert_array_equal(first["best_x"], second["best_x"])
    assert first["best_fitness"] == second["best_fitness"]
    assert first["history"] == second["history"]
    assert first["best_fitness"] < first["history"]["best"][0]
    assert first["best_fitness"] == sphere(first["best_x"])
    assert all(a >= b for a, b in zip(first["history"]["best"], first["history"]["best"][1:]))


@pytest.mark.parametrize("optimiser", BASELINES)
@pytest.mark.parametrize("budget", [1, 2, 100, 251])
def test_exact_budget_bounds_and_periodic_history(optimiser, budget):
    samples = []

    def flat_objective(x):
        assert x.shape == (3,)
        assert np.all((-2 <= x) & (x <= 5))
        samples.append(x.copy())
        return 1

    result = optimiser(flat_objective, 3, -2, 5, 7, budget)

    assert set(result) == {"best_x", "best_fitness", "evaluations", "history", "seed"}
    assert len(samples) == result["evaluations"] == budget
    assert type(result["evaluations"]) is int
    assert type(result["best_fitness"]) is float
    assert result["seed"] == 7
    expected_evals = sorted({1, budget, *range(100, budget + 1, 100)})
    assert result["history"] == {"evals": expected_evals, "best": [1.0] * len(expected_evals)}
    np.testing.assert_array_equal(result["best_x"], samples[0])


@pytest.mark.parametrize("optimiser", BASELINES)
def test_zero_budget_cannot_return_an_evaluated_candidate(optimiser):
    with pytest.raises(ValueError, match="max_evals"):
        optimiser(sphere, 3, -2, 5, 7, 0)


def test_random_search_samples_uniformly_and_keeps_the_best():
    rng = np.random.default_rng(18)
    expected_points = rng.uniform(-2, 5, size=(4, 2))
    best_index = np.argmin([sphere(x) for x in expected_points])

    result = run_random_search(sphere, 2, -2, 5, 18, 4)

    np.testing.assert_array_equal(result["best_x"], expected_points[best_index])


def test_hill_climber_moves_only_after_strict_improvements():
    rng = np.random.default_rng(18)
    expected_current = rng.uniform(-2, 5, size=2)
    samples = []
    scores = [5, 9, 4, 4]

    def scored_objective(x):
        samples.append(x.copy())
        return scores[len(samples) - 1]

    result = run_hill_climber(scored_objective, 2, -2, 5, 18, len(scores))

    np.testing.assert_array_equal(samples[0], expected_current)
    for index in range(1, len(scores)):
        expected = np.clip(expected_current + rng.normal(0, 0.7, size=2), -2, 5)
        np.testing.assert_allclose(samples[index], expected)
        if index == 2:
            expected_current = expected
    np.testing.assert_array_equal(result["best_x"], samples[2])
    assert result["history"] == {"evals": [1, 3, 4], "best": [5.0, 4.0, 4.0]}
