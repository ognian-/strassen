"""Rank seventeen is impossible at X(7,7)."""

from itertools import combinations_with_replacement
from math import comb

from . import _crosspairs as pair
from . import _positivehalf as half


def profiles(d):
    exc = [(r, k) for r in range(2, 5) for k in range(2 * r - 1, min(r + 3, r * r) + 1)]
    for count in range(4):
        for E in combinations_with_replacement(exc, count):
            a = 7 - sum(r for r, k in E)
            if a < 0 or a + sum(k for r, k in E) != d:
                continue
            for m in range(3):
                if a < m:
                    continue
                for p in range(a - m + 1):
                    t = a - m - p
                    used = m + 2 * p + 3 * t + sum(k + 2 for r, k in E)
                    if used <= 16:
                        yield E, m, p, t, used


def run(times, inputs):
    result = {}
    for d in range(7, 11):
        entries = {}
        for E, m, p, t, n in profiles(d):
            name = " ".join(f"{r}/{k}" for r, k in E) or "scalar"
            counts = entries.setdefault(name, [[], [], []])
            counts[m].append([p, t, n])
        result[d] = entries
    three = pair.three()
    unequal = pair.unequal()
    assert len(three) == 41 and len(unequal) == 35
    eq = [{**half.planes(k), **half.control(k)} for k in [1, 2]]
    assert all(c["instances"] == 3 * comb(8, 4) * c["allX"] for c in eq)
    return {"profiles": result, "three": three, "unequal": unequal, "equal": eq}
