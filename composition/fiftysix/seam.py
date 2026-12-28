"""Clipped derivative sums and two finite pressure certificates for each guard."""

from fractions import Fraction as Q
from functools import cache
from itertools import product

import numpy as np

from ..fiftyfive.ringtrace import bounds, heat
from ..fiftyfour import perturb
from ..lv_pilot.radius import guard, word

UNIT = 10**10
JETS = 10**24
GRID = 64


def pressure(cap, ordinary, inner, N=GRID, rounds=280):
    h = np.arange(N, cap * N + 1, dtype=np.int64)
    end = (2 * h + N + 2 * inner) // 3 - N
    s = len(h)
    stop = cap * N // 2 - N + 1
    zero = 2 * h[:stop] - N

    def step(v):
        w = np.empty_like(v)
        w[:s] = 9 * v[end + s * ordinary]
        w[:stop] += v[zero]
        if ordinary:
            w[s:] = 4 * v[:s]
        return w

    v = np.full(s * (1 + ordinary), 10**10, dtype=np.int64)
    for _ in range(rounds):
        w = step(v)
        assert 0 < w.min() <= w.max() < 10**12
        v = (w * 100000) // (w.max() // 100000)
    assert v.min() > 0
    ratios = [(int(y) * UNIT, 4 * int(x)) for x, y in zip(v, step(v))]
    return [min(y // x for y, x in ratios), max(-((-y) // x) for y, x in ratios)]


def linear(data, a):
    zeros = [w.count(0) for w in data]
    total = sum(5**z * a ** (8 - z) for z in zeros)
    mu = Q(sum(zeros), len(zeros))
    # (a/(2a-5))**mu, bounded on the same integer scale as the LV control.
    p, q = mu.numerator, mu.denominator
    lo, hi = 0, 10**9
    target = hi**q * a**p
    while hi - lo > 1:
        m = (lo + hi) // 2
        if m**q * (2 * a - 5) ** p <= target:
            lo = m
        else:
            hi = m
    values = {
        "mean": str(mu),
        "unconditional": bounds(Q(5 + a, 2 * a) ** 8),
        "guard": bounds(Q(total, len(zeros) * a**8)),
        "binary": bounds((1 - (1 - Q(5, a)) * mu / 8) ** 8),
        "cube": [lo, hi],
    }
    if a == 6:
        assert values == heat(zeros, 8)
    return [total, values]


@cache
def anchored(w, sign):
    M, R = perturb.M, perturb.R
    if not w:
        return 5 * R, 5 * R, JETS, JETS
    b = w[0]
    x, y, a, c = anchored(w[1:], sign)
    u = perturb.root(y if b else x, b, sign)[0]
    v = perturb.root(x if b else y, b, sign)[1]
    d, e = perturb.enclosure(u, v, sign)
    assert 3 * M < d <= e < 16 * M
    return u, v, a * M // e, -((-c * M) // d)


def readings(k, cap):
    start = 1 + 63**2 + 2 + k
    data = [word(n, 8) for n in range(start, start + 85)]
    good = [w for w in data if guard(w) <= cap]
    bad = [w for w in data if guard(w) > cap]
    entries = []
    for sign in (-1, 0, 1):
        err = [sum(anchored(w, sign)[j] for w in bad) for j in (2, 3)]
        boundary = [anchored(w, sign)[2:] for w in (data[0], word(start + 85, 8))]
        entries.append([sign, err, boundary])
    return {
        "start": start,
        "cap": cap,
        "count": len(good),
        "cut": [[sum(w), guard(w)] for w in (data[0], word(start + 85, 8))],
        "excluded": [start + i for i, w in enumerate(data) if w in bad],
        "linear": [linear(good, a) for a in (6, 8)],
        "analytic": entries,
    }


def run(times, inputs):
    clipped = [readings(k, cap) for cap, k in product((70, 94), (0, 1))]
    perturb.center.cache_clear()
    return {
        "clipped": clipped,
        "endpoint_weights": JETS,
        "pressure_scale": UNIT,
        "step_denominator": GRID,
        "pressure": [
            [
                cap,
                ordinary,
                pressure(cap, ordinary, True),
                pressure(cap, ordinary, False),
            ]
            for ordinary, cap in product((False, True), (70, 94))
        ],
    }
