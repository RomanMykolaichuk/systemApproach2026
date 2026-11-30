import json
from itertools import product

import pytest

from experiments import budget_curve, optimize, run_experiments, run_scenarios
from model import simulate


@pytest.mark.parametrize("capacities, expected, queues", [
    ((8, 5, 7), 50, (40, 30, 0)),
    ((12, 5, 7), 50, (0, 70, 0)),
    ((8, 10, 7), 70, (40, 0, 10)),
    ((8, 8, 8), 80, (40, 0, 0)),
    ((12, 12, 12), 120, (0, 0, 0)),
])
def test_scenarios(capacities, expected, queues):
    result = simulate(10, 12, *capacities)
    assert result["received"] == 120
    assert result["processed"] == expected
    assert (result["q1"], result["q2"], result["q3"]) == queues
    assert result["completion_percent"] == pytest.approx(100 * expected / 120)
    assert result["resource"] == sum(capacities)


@pytest.mark.parametrize("days, arrivals, capacities", [
    (1, 1, (1, 1, 1)), (30, 20, (1, 20, 20)),
    (30, 1, (20, 20, 20)), (10, 12, (8, 5, 7)),
    (1, 20, (20, 20, 20)), (15, 15, (20, 3, 1)),
])
def test_daily_conservation(days, arrivals, capacities):
    result = simulate(days, arrivals, *capacities)
    assert len(result["history"]) == days
    for day, row in enumerate(result["history"], 1):
        assert row["day"] == day
        assert day * arrivals == row["received"]
        assert row["received"] == row["processed"] + row["q1"] + row["q2"] + row["q3"]
        assert min(row["q1"], row["q2"], row["q3"]) >= 0
        assert row["processed"] == day * min(arrivals, *capacities)
        assert all(0 <= row[f"s{i}"] <= c for i, c in enumerate(capacities, 1))
    assert result["processed"] == result["history"][-1]["processed"]


@pytest.mark.parametrize("index, upper", [(0, 30), (1, 20), (2, 20), (3, 20), (4, 20)])
def test_invalid_parameters(index, upper):
    for value in (0, -1, upper + 1, 1.0, 1.5, True, False, "1", None):
        args = [10, 12, 8, 5, 7]
        args[index] = value
        with pytest.raises(ValueError):
            simulate(*args)


def test_all_experiments():
    rows = run_experiments()
    assert len(rows) == 729
    assert {(r["c1"], r["c2"], r["c3"]) for r in rows} == set(product(range(4, 13), repeat=3))
    for r in rows:
        assert r["processed"] == 10 * min(12, r["c1"], r["c2"], r["c3"])
        assert r["received"] == r["processed"] + r["q1"] + r["q2"] + r["q3"]


def test_optimization():
    result = optimize(24)
    assert result["max_processed"] == 80
    assert [(r["c1"], r["c2"], r["c3"]) for r in result["optimal_configurations"]] == [(8, 8, 8)]
    assert len(optimize(25)["optimal_configurations"]) == 4
    assert optimize(12)["max_processed"] == 40
    assert optimize(36)["max_processed"] == 120
    assert budget_curve() == [{"budget": b, "max_processed": 10 * (b // 3)} for b in range(12, 37)]


@pytest.mark.parametrize("budget", [11, 37, 24.0, True, "24", None])
def test_invalid_budget(budget):
    with pytest.raises(ValueError):
        optimize(budget)


def test_independence_and_json():
    first = simulate(10, 12, 8, 5, 7)
    first["history"][0]["q1"] = -100
    second = simulate(10, 12, 8, 5, 7)
    assert second["history"][0]["q1"] == 4
    assert second["bottlenecks"] == [2]
    assert simulate(10, 2, 8, 5, 7)["arrival_limited"] is True
    assert simulate(10, 2, 8, 5, 7)["bottlenecks"] == []
    assert [r["processed"] for r in run_scenarios()] == [50, 50, 70, 80, 120]
    json.dumps(second, allow_nan=False)
