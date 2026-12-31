"""Exact price of an overcomplete slope menu on one installed address."""

from fractions import Fraction as F
from itertools import combinations
from math import gcd, prod

from ..fiftyeight.exterior import multiply
from ._installed import Modular, N, O, combine, large, price
from .branches import magnify, mixed, replay


def bezout(row):
    """Integer combination realizing the nonnegative gcd."""
    v = 0
    z = []
    for t in row:
        a, b = v, abs(t)
        x, y, u, w = 1, 0, 0, (1 if t > 0 else -1)
        while b:
            k = a // b
            x, y, u, w = u, w, x - k * u, y - k * w
            a, b = b, a - k * b
        v = a
        z = [x * j for j in z] + [y]
    assert sum(a * b for a, b in zip(row, z, strict=True)) == v
    return v, z


def horizontal(t, D):
    y = [x * a for x, a in zip(t, D, strict=True)]
    g, u = bezout(y)
    assert g > 0
    k = sum(a * b for a, b in zip(u, D, strict=True))
    h, m = bezout([a - y[i] // g * k for i, a in enumerate(D)])
    j = sum(a * b for a, b in zip(m, y, strict=True)) // g
    z = [a - j * b for a, b in zip(m, u, strict=True)]
    assert sum(a * b for a, b in zip(z, D, strict=True)) == h
    assert sum(a * b for a, b in zip(z, y, strict=True)) == 0
    assert h and h * g == gcd(
        *(D[i] * D[j] * (t[j] - t[i]) for i, j in combinations(range(len(t)), 2))
    )
    return h, z


def paid(t, D, s=1):
    h, z = horizontal(t, D)
    p = N[0]
    ref = 13
    terms = [
        magnify(combine(p, O[ref], a, s * a), b) for a, b in zip(t, D, strict=True)
    ]
    assert all(map(mixed, terms))
    H = Modular()
    H.include(large)
    assert H.include(multiply(*r) for r in terms) == 177
    charge = -s * sum(a * a * b * c for a, b, c in zip(t, D, z, strict=True))
    replay(
        [(u, F(c, h)) for u, c in zip(terms, z, strict=True)],
        {ref: F(charge, h)},
        2 * h,
    )
    return {
        "slopes": t,
        "stored": D,
        "sign": s,
        "read": z,
        "reference": charge,
        "d": 2 * h,
        "prices": price(2 * h),
    }


def run(times, inputs):
    result = []
    for s in (1, -1):
        for t in [(-1, 1, 2), (-1, 1, 4)]:
            for z in [t, *combinations(t, 2)]:
                result.append(paid(z, [1] * len(z), s))
        for D in [(1, 1), (3, 1), (2, 1), (2, 3), (1, 4)]:
            result.append(paid((2, -3), D, s))
    a = [2, 3, 5, 7, 11, 13, 17, 19, 23]
    M = prod(a)
    t = [1 + M // q for q in a]
    orders = []
    for m in range(1 << (len(a) - 2)):
        T = [t[0], t[1]] + [t[i + 2] for i in range(len(a) - 2) if m >> i & 1]
        h, z = horizontal(T, [1] * len(T))
        assert h == prod(q for i, q in enumerate(a[2:]) if not m >> i & 1)
        orders.append([m, 2 * h, price(2 * h)])
    big = [paid(t, [1] * len(t))]
    for j in range(len(a)):
        row = paid(t[:j] + t[j + 1 :], [1] * (len(t) - 1))
        assert row["d"] % (2 * a[j]) == 0
        big.append(row)
    for i, j in combinations(range(2, len(a)), 2):
        retained = [x for k, x in enumerate(t) if k not in (i, j)]
        assert paid(retained, [1] * len(retained))["d"] == 2 * a[i] * a[j]
    return {"examples": result, "weights": a, "deletion": big, "protected": orders}
