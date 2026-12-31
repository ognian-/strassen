"""Exact interval checks of the critical early rate on the six-name stock tape."""

from fractions import Fraction as Q
from functools import cache
from math import exp, factorial, log

UNIT = 10**28
HIGH = Q("0.925968450")
LOW = Q("0.925968448")
TRIAL = Q("0.134326")
ROOT = Q("0.35279548499747")


@cache
def small(z):
    assert 1 <= z <= 2
    t = (z - 1) / (z + 1)
    a, b = t.as_integer_ratio()
    # 36 terms, floor each term separately. At 1/3 the tail is <1 unit.
    assert 2 * UNIT * 9 < 8 * 73 * 3**73
    l = sum(2 * UNIT * a**i // (b**i * i) for i in range(1, 73, 2))
    return Q(l, UNIT), Q(l + 37, UNIT)


@cache
def ln(x):
    z = Q(x)
    assert z > 0
    k = 0
    while z > 2:
        k += 1
        z /= 2
    while z < 1:
        k -= 1
        z *= 2
    a, b = small(z)
    c, d = small(Q(2))
    return a + min(k * c, k * d), b + max(k * c, k * d)


def power(x):
    """Enclose exp(x) for rational |x| <= 10 by monotone recurrence."""
    if x < 0:
        l, h = power(-x)
        return 1 / h, 1 / l
    assert x <= 10 and UNIT * 10**100 * 2 < factorial(100)
    a, b = x.as_integer_ratio()
    s = t = u = v = UNIT
    for i in range(1, 100):
        u = (u * a) // (b * i)
        v = (v * a + b * i - 1) // (b * i)
        s += u
        t += v
    return Q(s, UNIT), Q(t + 1, UNIT)


def lower(t=TRIAL, p=ROOT):
    # Bound the value and the derivative of the convex objective at
    # a single rational p. The tangent at p holds over the whole unit interval.
    x0, x1 = power(-t * ln(p)[1])[0], power(-t * ln(p)[0])[1]
    slope0 = -t * x1 / p
    slope1 = -t * x0 / p
    entry = []
    for j in (2, 3):
        q0 = power(-ln(j)[1] / t)[0]
        q1 = power(-ln(j)[0] / t)[1]
        l, r = 1 - p + p * q0, 1 - p + p * q1
        v0 = power(-t * ln(r)[1])[0]
        v1 = power(-t * ln(l)[0])[1]
        slope0 += t * (1 - q1) * v0 / r
        slope1 += t * (1 - q0) * v1 / l
        entry.append(v0)
    assert slope0 <= slope1
    margin = (
        x0
        + sum(entry)
        - max(abs(slope0), abs(slope1))
        - 3 * power(LOW * t * ln(2)[1])[1]
    )
    assert margin > Q(1, 10**11)
    return int(margin * 10**14)


def candidate(t):
    # Floating arithmetic only selects rational test distributions.
    # The archived choices are verified without using the selector.
    if not t:
        return [Q(1, 3), Q(0), Q(0)]
    ds = [exp(-log(j) / float(t)) for j in (2, 3)]
    lo, hi = 0.0, 1.0
    for _ in range(45):
        p = (lo + hi) / 2
        u = float(1 + t)
        s = p ** (-u) - sum((1 - d) * (1 - p + p * d) ** (-u) for d in ds)
        if s > 0:
            lo = p
        else:
            hi = p

    def grid(x):
        return Q(round(10**10 * x), 10**10)

    return [grid(p)] + [grid(p * d / (1 - p + p * d)) for d in ds]


def witness(a, b, col):
    p, v, w = col
    assert 0 < p < 1 and 0 <= v <= 1 and 0 <= w <= 1 and a < b
    r = HIGH * ln(2)[0]
    terms = []
    for y, d in [(Q(1), 1), (v, 2), (w, 3)]:
        k = 0
        if y:
            k += y * ln(y / p)[1]
        if y != 1:
            k += (1 - y) * ln((1 - y) / (1 - p))[1]
        terms.append((y * ln(d)[1], k - r))
    for t in (a, b):
        if not t:
            if v or w:
                return False
        elif sum(power(x + y * t)[1] for x, y in terms) > 3:
            return False
    return True


def cover(a=Q(0), b=Q(2)):
    trial = candidate((a + b) / 2 if a else a)
    if witness(a, b, trial):
        yield [a, b, *trial]
        return
    assert b - a > Q(1, 10**8)
    yield from cover(a, (a + b) / 2)
    yield from cover((a + b) / 2, b)
