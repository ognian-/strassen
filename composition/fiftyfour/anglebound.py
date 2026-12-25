"""Worst regret of learning the old purchase decision on a whole prescribed class."""

from collections import Counter
from fractions import Fraction
from functools import cache

from ..fortyseven.common import get


def gap(a, b, d, r):
    # d and the returned loss are in fifths. The two sign radii are
    # respectively 10 and 5, with every possible change a step of 10.
    w = 10 * min(a, r) + 5 * max(0, r - a)
    near = min(abs(d + j) for j in range(-w, w + 1, 10))
    return max(0, 10 * a + 5 * b - w - near)


def closed(a, b, d, k, c):
    return min((c * r + gap(a, b, d, r), r) for r in range(min(k, a + b) + 1))


@cache
def dp(a, b, d, k, c):
    best = max(0, 10 * a + 5 * b - abs(d))
    if k and a:
        best = min(best, c + max(dp(a - 1, b, d + x, k - 1, c) for x in (-10, 0, 10)))
    if k and b:
        best = min(best, c + max(dp(a, b - 1, d + x, k - 1, c) for x in (-5, 5)))
    return best


def run(times, inputs):
    # Exhaust at integer and half-fifth tariffs, including a free sensor.
    tests = 0
    for c in (0, Fraction(5, 2), 5, 7, 10):
        for a in range(8):
            for b in range(8):
                for k in range(min(5, a + b) + 1):
                    for d in range(10 * (2 * a + b) + 2):
                        v, _ = closed(a, b, d, k, c)
                        assert v == dp(a, b, d, k, c)
                        tests += 1
        dp.cache_clear()
    trials = []
    for group, L in get("unsigned", inputs)["groups"]:
        for price in (1, 2):
            rows = []
            for j, _, m, a, u in L:
                b = m - a - u
                d = -2 * m + 5 * (1 - price) * b
                v = [gap(a, b, d, r) for r in range(a + b + 1)]
                z = next(i for i, t in enumerate(v) if not t)
                q = [closed(a, b, d, k, 5) for k in (3, a + b)]
                assert q[1][0] == dp(a, b, d, a + b, 5)
                rows.append([j, a, b, d, v[0], z, *q])
            trials.append(
                [
                    group,
                    price,
                    sorted(Counter(x[5] for x in rows).items()),
                    sorted(Counter(x[6][1] for x in rows).items()),
                    [sum(r[t][0] for r in rows) for t in (6, 7)],
                    sum(r[4] for r in rows),
                    rows,
                ]
            )
    return {"tests": tests, "charts": trials}
