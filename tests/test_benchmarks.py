import math

import numpy as np
import pytest

from benchmarks.functions import BENCHMARKS, ackley, griewank, rastrigin, rosenbrock, sphere


@pytest.mark.parametrize("name", BENCHMARKS)
@pytest.mark.parametrize("dim", [10, 30])
def test_benchmarks_return_zero_at_their_optima(name, dim):
    x = np.ones(dim) if name == "rosenbrock" else np.zeros(dim)
    value = BENCHMARKS[name]["fn"](x)
    assert type(value) is float
    assert value == 0.0


@pytest.mark.parametrize(
    ("fn", "point", "expected"),
    [
        (sphere, [3, -4], 25),
        (rosenbrock, [1, 2, 3], 201),
        (rastrigin, [0.5, -0.5], 40.5),
        (ackley, [1, 1], 20 * (1 - math.exp(-0.2))),
        (griewank, [math.pi / 2, 0], 1 + math.pi**2 / 16000),
    ],
)
def test_benchmarks_match_hand_calculated_values(fn, point, expected):
    x = np.array(point, dtype=float)
    assert fn(x) == pytest.approx(expected)
    np.testing.assert_array_equal(x, point)


def test_registry_matches_runner_contract():
    expected = {
        "sphere": (sphere, -100, 100),
        "rosenbrock": (rosenbrock, -30, 30),
        "rastrigin": (rastrigin, -5.12, 5.12),
        "ackley": (ackley, -32, 32),
        "griewank": (griewank, -600, 600),
    }
    assert set(BENCHMARKS) == set(expected)
    for name, (fn, lower, upper) in expected.items():
        assert BENCHMARKS[name] == {"fn": fn, "lower": lower, "upper": upper}

@pytest.mark.parametrize("name", BENCHMARKS)
def test_integer_arrays_do_not_overflow(name):
    fn = BENCHMARKS[name]["fn"]
    integer_point = np.array([20, -20], dtype=np.int16)
    assert fn(integer_point) == fn(integer_point.astype(float))
