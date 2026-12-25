"""Parity checks that release a clean reserve. Prices in twelfths."""

from functools import cache
from itertools import product

from ..fiftythree.tariffs import bound, individual
from .common import past


def capacity(m, b):
    return (1 << b) - (1 << (b - m)) - m


def reserve(n, u, p, c, s):
    a = min(c, 6)
    return min(n * p, n * a + s)


@cache
def candidates(n):
    B = bound(n, 0, True) - n
    return tuple((capacity(m, b), m, b) for b in range(2, B) for m in range(1, b))


def tariff(n, u, p, c, s):
    vals = [
        (reserve(n, u, p, c, s), 0, 0, 0),
        (n * u + 12 + s, 0, 0, -1),
        (bound(n, 0, True) * u, n, 0, 0),
    ]
    for k, m, b in candidates(n):
        clean = (k + m) * u + reserve(n - k, u, p, c, s)
        vals.append((max(clean, (n + b) * u), k, m, b))
    return min(vals)


def relax(n, u, p, c, s):
    # Relax all actual positions to d free dimensions and a simplex
    # of error hypotheses. The spent states may also stop early.
    a = min(c, 6)

    @cache
    def spent(d, m):
        v = d * a + min(12, (m - 1) * a) + (s if d + m > 1 else 0)
        if d:
            v = min(v, min(u, p) + spent(d - 1, m))
        if m > 1:
            v = min(v, min(u, p) + spent(d, (m + 1) // 2))
        return v

    @cache
    def live(d, e):
        v = d * a + min(12, e * a) + (s if d + e else 0)
        if d:
            v = min(v, u + max(live(d - 1, e + 1), spent(d, 1)), p + live(d - 1, e))
        for j in range(1, e + 1):
            v = min(
                v,
                u + max(live(d, e - j), spent(d, j + 1)),
                p + max(live(d, e - j), spent(d, j)),
            )
        return v

    return live(n, 0)


def cohorts():
    return product(range(1, 8), range(1, 15), range(1, 7), (0, 3, 12))


def run(times, inputs):
    assert past(51, "menus")["paths"]["losses"] == [[0, 1, 1], [1, 0, 1]]
    rows = []
    for n in range(1, 14):
        examples = {}
        count = [0] * 3
        for u, p, c, s in cohorts():
            v, k, m, b = tariff(n, u, p, c, s)
            a = min(6, c)
            left = min(individual(n, u, p, c, s))
            basic = min(n * p, bound(n, 0, 1) * u, n * a + s, n * u + 12 + s)
            assert v <= min(left, basic)
            assert v == relax(n, u, p, c, s)
            count[0] += v < left
            if v < basic:
                count[1 + bool(s)] += 1
                key = (k, m, b, int(bool(s)), int((n - k) * p <= (n - k) * a + s))
                examples.setdefault(key, [u, p, c, s, basic, v])
        rows.append([n, candidates(n), count, sorted(examples.items())])
    thresholds = []
    for B in range(2, 31):
        lo = (1 << (B - 1)) - (B - 1)
        hi = (1 << B) - 1 - B
        cutoff = B * ((1 << (B - 2)) - 1)
        if B >= 4:
            assert cutoff > hi
        thresholds.append([B, lo, hi, cutoff])
    return {"sample": rows, "thresholds": thresholds}
