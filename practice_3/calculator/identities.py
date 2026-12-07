import math
import random

from practice_3.calculator.semestr_task import divide, multi, summa


CHECK_NAMES = (
    "z + w = w + z",
    "z * w = w * z",
    "z + 0 = z",
    "z * 1 = z",
    "(z / w) * w ≈ z",
)


def generate_pairs():
    generator = random.Random(42)
    pairs = []
    for _ in range(30):
        first = [generator.randint(-10, 10), generator.randint(-10, 10)]
        second = [generator.randint(-10, 10), generator.randint(-10, 10)]
        while second == [0, 0]:
            second = [generator.randint(-10, 10), generator.randint(-10, 10)]
        pairs.append((first, second))
    return pairs


def numbers_close(actual, expected):
    if type(actual) is not list or type(expected) is not list:
        return False
    if len(actual) != 2 or len(expected) != 2:
        return False
    return all(
        math.isclose(first, second, rel_tol=1e-9, abs_tol=1e-9)
        for first, second in zip(actual, expected)
    )


def create_report(pairs=None):
    if pairs is None:
        pairs = generate_pairs()
    report = {
        name: {"passed": 0, "total": 0, "counterexample": None}
        for name in CHECK_NAMES
    }

    for first, second in pairs:
        quotient = divide(first + second)
        restored = "error" if quotient == "error" else multi(quotient + second)
        checks = [
            (summa(first + second), summa(second + first)),
            (multi(first + second), multi(second + first)),
            (summa(first + [0, 0]), first),
            (multi(first + [1, 0]), first),
            (restored, first),
        ]
        for name, (actual, expected) in zip(CHECK_NAMES, checks):
            result = report[name]
            result["total"] += 1
            if numbers_close(actual, expected):
                result["passed"] += 1
            elif result["counterexample"] is None:
                result["counterexample"] = {
                    "z": first.copy(),
                    "w": second.copy(),
                    "actual": actual,
                    "expected": expected,
                }
    return report
