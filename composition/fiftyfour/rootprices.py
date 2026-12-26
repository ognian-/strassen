"""Minimum fixed and adaptive prices with only length and weight disclosed."""

from ._prioritysets import build
from ._rootprices import compare, statistics, table

PAIRS = (
    ("gap", "both"),
    ("displacement", "both"),
    ("stem", "separate"),
    ("separate", "together"),
)


def universal(n, s):
    if s in (0, 1, n):
        return 0
    if (n - 1) % (s - 1) == 0:
        return n - 1
    if n - s + 1 >= n // 2:
        return n - 2
    return None


def audit(n, data):
    for s in range(n + 1):
        for label in ("gap", "displacement", "both"):
            _a, f, _mask, d, *_ = data[label][s, -1]
            price = universal(n, s)
            assert price is None or f == price
            assert f <= n - 2 or f == price
            if price == n - 1:
                assert d == price
            if n >= 4 and s == n - 1:
                assert d == (n + 1) // 2 and f == 2 * n // 3
    for _a, _b, hist, *_ in compare(data, PAIRS):
        assert all(min(u, v) >= 0 for u, v, _ in hist)


def run(times, inputs):
    result = []
    with build("rootprices") as exe:
        for n in range(1, 17):
            data = table(exe, n)
            audit(n, data)
            result.append([n, statistics(data, False), compare(data, PAIRS)])
    return {"byLength": result}
