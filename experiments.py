"""Контрольні сценарії, повний перебір та ресурсна оптимізація."""
from itertools import product

from model import simulate, validate_int

DAYS = 10
ARRIVALS = 12
SCENARIOS = (
    ("A", "Базовий", 8, 5, 7),
    ("B", "Посилення відбору", 12, 5, 7),
    ("C", "Посилення аналізу", 8, 10, 7),
    ("D", "Баланс", 8, 8, 8),
    ("E", "Максимум", 12, 12, 12),
)


def run_scenarios():
    return [{"id": code, "name": name, **simulate(DAYS, ARRIVALS, c1, c2, c3)}
            for code, name, c1, c2, c3 in SCENARIOS]


def run_experiments():
    """729 конфігурацій; без щоденної історії для компактної відповіді API."""
    results = []
    for c1, c2, c3 in product(range(4, 13), repeat=3):
        result = simulate(DAYS, ARRIVALS, c1, c2, c3)
        del result["history"]
        results.append(result)
    return results


def _best_under_budget(results, budget):
    feasible = [row for row in results if row["resource"] <= budget]
    maximum = max(row["processed"] for row in feasible)
    best = [row for row in feasible if row["processed"] == maximum]
    return {"budget": budget, "max_processed": maximum,
            "feasible_count": len(feasible), "optimal_configurations": best}


def optimize(budget=24):
    """Повертає всі оптимальні конфігурації за C <= budget."""
    validate_int("budget", budget, 12, 36)
    return _best_under_budget(run_experiments(), budget)


def budget_curve():
    """Максимум результативності для кожного бюджету 12–36."""
    results = run_experiments()
    return [{"budget": b, "max_processed": _best_under_budget(results, b)["max_processed"]}
            for b in range(12, 37)]


def main():
    print(f"Digital Research Lab: {DAYS} днів, {ARRIVALS} джерел/день")
    print("Сценарій | c1/c2/c3 | Ресурс | Результат | Черги | Частка")
    for row in run_scenarios():
        print(f"{row['id']} | {row['c1']}/{row['c2']}/{row['c3']} | "
              f"{row['resource']} | {row['processed']} | "
              f"{row['q1']}/{row['q2']}/{row['q3']} | {row['completion_percent']:.1f}%")
    print(f"Перебрано конфігурацій: {len(run_experiments())}")
    result = optimize(24)
    print(f"Бюджет 24: максимум {result['max_processed']}, оптимальних конфігурацій: "
          f"{len(result['optimal_configurations'])}")
    for row in result["optimal_configurations"]:
        print(f"  {row['c1']}/{row['c2']}/{row['c3']}")


if __name__ == "__main__":
    main()
