import csv
import gzip
import json

from experiments.runner import (ALGORITHM_NAMES, YAO_BUDGETS, build_tasks, evals_to_target,
                                main, run_task)


def test_evals_to_target_first_hit():
    history = {"evals": [100, 200, 300], "best": [1.0, 1e-9, 1e-12]}
    assert evals_to_target(history) == 200
    assert evals_to_target({"evals": [100], "best": [1.0]}) is None


def test_build_tasks_covers_every_combination():
    tasks = build_tasks("main", ALGORITHM_NAMES, ["sphere", "ackley"], [10, 30], range(30))
    assert len(tasks) == 4 * 2 * 2 * 30
    assert {t["max_evals"] for t in tasks if t["dim"] == 10} == {100_000}
    assert {t["max_evals"] for t in tasks if t["dim"] == 30} == {300_000}
    assert not any(t["run_to_budget"] for t in tasks)


def test_yao_suite_uses_matched_budgets_and_full_runs():
    tasks = build_tasks("yao", ["ga"], list(YAO_BUDGETS), [30], [0])
    assert {t["function"]: t["max_evals"] for t in tasks} == YAO_BUDGETS
    assert all(t["run_to_budget"] for t in tasks)


def test_every_algorithm_respects_budget():
    for algorithm in ALGORITHM_NAMES:
        task = {"suite": "main", "algorithm": algorithm, "function": "sphere", "dim": 5,
                "seed": 0, "max_evals": 1050, "run_to_budget": False}
        row, history = run_task(task)
        assert row["evaluations"] <= 1050
        assert row["algorithm"] == algorithm and row["seed"] == 0
        assert history["evals"][-1] <= 1050


def test_run_to_budget_disables_ga_early_stop():
    task = {"suite": "yao", "algorithm": "ga", "function": "sphere", "dim": 2,
            "seed": 0, "max_evals": 20_000, "run_to_budget": True}
    row, _ = run_task(task)
    assert row["evaluations"] == 20_000


def test_same_seed_same_rows(tmp_path):
    args = ["--quick", "--functions", "sphere", "--dims", "5", "--workers", "1"]
    main(args + ["--out", str(tmp_path / "a")])
    main(args + ["--out", str(tmp_path / "b")])

    def rows(d):
        with open(d / "runs.csv") as f:
            return [{k: v for k, v in r.items() if k != "seconds"} for r in csv.DictReader(f)]

    assert rows(tmp_path / "a") == rows(tmp_path / "b")
    assert len(rows(tmp_path / "a")) == 4 * 3   # 4 algorithms x 3 quick seeds
    with gzip.open(tmp_path / "a" / "histories.json.gz", "rt") as f:
        assert len(json.load(f)) == 12
