"""Five continuous benchmark objectives for bounded real vectors."""

import numpy as np


def sphere(x):
    """Sum the squares of all coordinates."""
    # A smooth bowl. Easiest one, mostly tests whether we can fine-tune.
    x = np.asarray(x, dtype=float)
    return float(np.sum(np.square(x)))


def rosenbrock(x):
    """Sum the Rosenbrock terms over neighbouring coordinates."""
    # A long curved valley. Minimum is at all ones, not all zeros.
    x = np.asarray(x, dtype=float)
    return float(np.sum(100 * np.square(x[1:] - np.square(x[:-1])) + np.square(x[:-1] - 1)))


def rastrigin(x):
    """Evaluate the quadratic with a periodic cosine term on each axis."""
    # A bowl plus a cosine ripple, which makes the egg-tray of local dips
    x = np.asarray(x, dtype=float)
    return float(np.sum(np.square(x) + 10 * (1 - np.cos(2 * np.pi * x))))


def ackley(x):
    """Evaluate Ackley's radial and periodic terms."""
    # Mostly flat with ripples, and one deep hole in the middle
    x = np.asarray(x, dtype=float)
    radius = np.sqrt(np.mean(np.square(x)))
    mean_cosine = np.mean(np.cos(2 * np.pi * x))
    # expm1 computes exp(z) - 1 accurately near the optimum.
    return float(-20 * np.expm1(-0.2 * radius) - np.e * np.expm1(mean_cosine - 1))


def griewank(x):
    """Evaluate the quadratic and product-of-cosines terms."""
    # A wide bowl with small bumps. The product term ties the coordinates together.
    x = np.asarray(x, dtype=float)
    scales = np.sqrt(np.arange(1, x.size + 1))
    return float(np.sum(np.square(x)) / 4000 + (1 - np.prod(np.cos(x / scales))))


BENCHMARKS = {
    "sphere": {"fn": sphere, "lower": -100, "upper": 100},
    "rosenbrock": {"fn": rosenbrock, "lower": -30, "upper": 30},
    "rastrigin": {"fn": rastrigin, "lower": -5.12, "upper": 5.12},
    "ackley": {"fn": ackley, "lower": -32, "upper": 32},
    "griewank": {"fn": griewank, "lower": -600, "upper": 600},
}
