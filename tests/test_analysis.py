import numpy as np
import pandas as pd

from analysis.plots import best_at
from analysis.stats import compare, holm, summary_table


def fake_runs():
    rng = np.random.default_rng(0)
    rows = []
    for seed in range(30):
        rows.append({"function": "sphere", "dim": 10, "algorithm": "ga", "seed": seed,
                     "best_fitness": rng.uniform(0, 1), "success": False, "evals_to_target": np.nan})
        rows.append({"function": "sphere", "dim": 10, "algorithm": "random_search", "seed": seed,
                     "best_fitness": rng.uniform(100, 200), "success": False, "evals_to_target": np.nan})
    return pd.DataFrame(rows)


def test_summary_table_matches_numpy():
    runs = fake_runs()
    row = summary_table(runs).query("algorithm == 'ga'").iloc[0]
    values = runs.query("algorithm == 'ga'")["best_fitness"].to_numpy()
    assert row["runs"] == 30
    assert np.isclose(row["best"], values.min()) and np.isclose(row["worst"], values.max())
    assert np.isclose(row["median"], np.median(values))
    assert np.isclose(row["std"], values.std(ddof=1))  # sample std, not population


def test_holm_known_values():
    # Hand-worked: sorted p = 0.01, 0.02, 0.04 -> x3, x2, x1 = 0.03, 0.04, 0.04
    assert np.allclose(holm([0.04, 0.01, 0.02]), [0.04, 0.03, 0.04])
    assert holm([0.9, 0.8])[0] <= 1.0


def test_compare_detects_clear_difference():
    result = compare(fake_runs(), "ga", ["random_search"]).iloc[0]
    assert result["result"] == "better" and result["p_holm"] < 1e-6


def test_compare_identical_samples_not_significant():
    runs = fake_runs()
    copy = runs.query("algorithm == 'ga'").assign(algorithm="ga_fixed")
    result = compare(pd.concat([runs, copy]), "ga", ["ga_fixed"]).iloc[0]
    assert result["result"] == "no significant difference"


def test_best_at_carries_last_value_forward():
    history = {"evals": [100, 300], "best": [5.0, 2.0]}
    values = best_at(history, np.array([50, 100, 200, 300, 400]))
    assert np.isnan(values[0])
    assert list(values[1:]) == [5.0, 5.0, 2.0, 2.0]
