"""Детермінована модель трьох послідовних підсистем."""


def validate_int(name, value, low, high):
    """Приймаємо лише цілі числа, не bool, float або рядки."""
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name}: очікується ціле число від {low} до {high}")


def simulate(days, arrivals, c1, c2, c3):
    """Повертає JSON-сумісний результат незалежного експерименту."""
    validate_int("days", days, 1, 30)
    for name, value in (("arrivals", arrivals), ("c1", c1), ("c2", c2), ("c3", c3)):
        validate_int(name, value, 1, 20)

    q1 = q2 = q3 = processed = 0
    history = []
    for day in range(1, days + 1):
        # Відбір: додаємо нові джерела до першої черги.
        q1 += arrivals
        s1 = min(q1, c1)
        q1 -= s1
        q2 += s1

        # Аналіз: джерела з відбору доступні вже цього дня.
        s2 = min(q2, c2)
        q2 -= s2
        q3 += s2

        # Узагальнення: лише завершені джерела є результатом системи.
        s3 = min(q3, c3)
        q3 -= s3
        processed += s3
        history.append({"day": day, "received": day * arrivals,
                        "processed": processed, "q1": q1, "q2": q2, "q3": q3,
                        "s1": s1, "s2": s2, "s3": s3})

    received = days * arrivals
    capacities = (c1, c2, c3)
    minimum = min(capacities)
    return {
        "days": days, "arrivals": arrivals, "c1": c1, "c2": c2, "c3": c3,
        "received": received, "processed": processed,
        "q1": q1, "q2": q2, "q3": q3,
        "completion_percent": 100 * processed / received,
        "resource": sum(capacities),
        "bottlenecks": [i for i, c in enumerate(capacities, 1) if c == minimum and c <= arrivals],
        "arrival_limited": arrivals <= minimum,
        "history": history,
    }
