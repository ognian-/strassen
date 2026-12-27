"""Six orders of the normalized inverse transfer and a guarded control."""

from collections import Counter
from functools import cache
from itertools import product
from math import gcd, log

from ._moments import Q, cycle, read
from .quartic import FIRST, SECOND, coefficients, steps


def rotations(w):
    return [w[j:] + w[:j] for j in range(len(w))]


def lags(w):
    return [sum(x.conjugate() * y for x, y in zip(w, w[j:])) for j in range(len(w))]


def square_lags(w):
    E = [int(x.real**2 + x.imag**2) for x in w]
    return [sum(x * y for x, y in zip(E, t)) for t in rotations(E)]


def guarded(w):
    E = [int(x.real**2 + x.imag**2) for x in w]
    n = len(w)
    assert gcd(n, 7) == 1
    v = [E[(7 * i + 4) % n] - E[(7 * i + 3) % n] for i in range(n)]
    assert sum(v) == 0
    # Number and first two moments of weights of cyclic independent sets.
    counts = Counter()
    for first in (0, 1):
        a, b = (
            (Counter({0: 1}), Counter())
            if not first
            else (Counter(), Counter({v[0]: 1}))
        )
        for x in v[1:]:
            a, b = a + b, Counter({t + x: m for t, m in a.items()})
        counts.update(a)
        if not first:
            counts.update(b)
    return counts


def moments(d, n):
    return [sum(t**k * m for t, m in d.items()) for k in range(n + 1)]


def branch(u, v):
    a, b = guarded(u), guarded(v)
    # A finite exponential polynomial with N exponents is detected by
    # moments 0 through N-1 by Vandermonde inversion.
    i = 2
    while a != b and moments(a, i) == moments(b, i):
        i += 1
        assert i < len(set(a) | set(b))
    return {
        "first_order": 2 * i if a != b else None,
        "moments": [moments(d, i) for d in (a, b)],
    }


@cache
def pressure(w):
    a = cycle(w)
    e, b, c, t = coefficients(w)
    assert read(a[2]) == Q(e, 4) and read(a[3]) == Q(3 * int(b.real), 8)
    assert a[4][0][0] == Q(t.numerator, t.denominator)
    assert a[4][2] == (Q(9 * int(c.real), 32), Q(9 * int(c.imag), 32))
    return a


def compare(x, y, close):
    u, v = (tuple(steps(w, close)) for w in (x, y))
    n = len(u)
    a, b = map(pressure, (u, v))
    fixed = [read(p) - read(q) for p, q in zip(a, b)]
    mean = [p.get(0, (0,))[0] - q.get(0, (0,))[0] for p, q in zip(a, b)]

    def first(seq):
        return next((i for i, t in enumerate(seq) if t), None)

    r, s = first(fixed), first(mean)
    # Dimension comparisons at the first discrepancy only. Shared
    # coefficients at lower orders must also match as functions of s.
    assert a[:4] == b[:4]
    if r and r > 4:
        assert a[4] == b[4] and square_lags(u) == square_lags(v)
    if s and s > 4:
        assert square_lags(u) == square_lags(v)
    return {
        "words": [x, y],
        "close": close,
        "energy_power_equal": square_lags(u) == square_lags(v),
        "log_difference_fixed": list(map(str, fixed[4:])),
        "log_difference_angular_mean": list(map(str, mean[4:])),
        "first_dimension_fixed": [r, float(fixed[r]) / (n * log(2))] if r else None,
        "first_dimension_angular_mean": [s, float(mean[s]) / (n * log(2))]
        if s
        else None,
        "branch": branch(u, v),
    }


def run(times, inputs):
    pairs = [
        (u, v)
        for u, v in product(rotations(FIRST), rotations(SECOND))
        if lags(steps(u, False)) == lags(steps(v, False))
    ]
    assert len(pairs) == 8 and pairs[0] == (FIRST, SECOND)
    controls = [
        compare(u, v, z)
        for u, v in (("AB", "BA"), ("AABB", "ABAB"), (FIRST, SECOND))
        for z in (True, False)
    ]
    table = [compare(x, y, True) for x, y in pairs]
    return {"controls": controls, "holonomy": table}
