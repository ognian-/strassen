"""Positive definiteness with a separate charge for windows ending on a path."""

from fractions import Fraction as F
from itertools import chain, pairwise

from sympy import expand, symbols

from ..fortyseven.common import past
from .halfprice import EXPLICIT, tri


def kernel(taps):
    h0 = 10**6
    e = F(1, h0)
    rho = F(1, 1000)
    pi = F(22, 7)
    K = F(943, 100)
    assert 3 * pi < K
    # r/h between 1.5 - 3.5/h and 1.5 + e
    assert F(3, 2) - F(7, 2 * h0) > F(1499, 1000)
    assert F(3, 2) + e < F(1501, 1000)
    phase = K * (e + F(3, h0))
    c = F(212, 1000)
    assert (1 - phase**2 / 2) * 2 / (3 * pi) > c
    err = [0, K * e]
    for j in range(2, len(taps)):
        end = F(j) + F(501, 1000)
        E = K * tri(j - 1) * e
        for i in range(3, j + 1):
            fee = (i // 2) * F(1499, 1000) + (i % 2) * F(499, 1000)
            E += (i - 2) * rho * (1 + K * (end - fee))
        err.append(E)
    bound = [1 + 2 * rho, -c + err[1] + rho + K * e / 2]
    bound.extend(-c + err[j] + err[j - 1] for j in range(2, len(taps)))
    score = sum(
        x * y * bound[abs(i - j)]
        for i, x in enumerate(taps)
        for j, y in enumerate(taps)
    )
    return {
        "taps": taps,
        "errors": list(map(str, err)),
        "upper": list(map(str, bound)),
        "score": str(score),
    }


def check(bins):
    full = sorted(chain.from_iterable(bins))
    r = len(full)
    h = r - len(bins)
    m = sum(len(v) > 1 for v in bins)
    d = sum(full) - tri(r)
    D = h * (2 * r + 1 - 3 * h) // 2 + 3 * d
    A = tri(r) - tri(r - h) + d
    H = sum(x + y for b in bins for x, y in pairwise(b))
    assert m * m <= 2 * A - H <= D
    S = set(full)
    Z = []
    penalties = 0
    for i in range(2, 8):
        t = [sum(b[a : a + i]) for b in bins for a in range(len(b) - i + 1)]
        assert not S.intersection(t) and len(set(t)) == len(t)
        S.update(t)
        z = h - len(t)
        assert 0 <= z <= (i - 2) * m
        charge = ((i // 2) * r + (i % 2) * (r - h)) * z
        assert sum(t) <= i * A - charge + (i // 2) * d
        penalties += charge
        gap = tri(r + (i - 1) * h) + tri(i - 1) * D - penalties - sum(S)
        assert gap >= 0
        Z.append([z, gap])
    return [r, h, m, d, D, Z]


def run(times, inputs):
    w = [3, 7, 9, 10, 10, 9, 7, 3]
    checks = [kernel(v) for v in ([1] * 7, [1] * 8, [1, 2, 3, 3, 3, 3, 2, 1], w)]
    assert F(checks[-1]["score"]) < -7
    r, h, d, j = symbols("r h d j")

    def T(x):
        return x * (x + 1) / 2

    D = h * (2 * r + 1 - 3 * h) / 2 + 3 * d
    assert (
        expand(
            T(r)
            + d
            + (T(j) - 1) * (T(r) - T(r - h) + d)
            - T(r + (j - 1) * h)
            - T(j - 1) * D
            - j * (2 - j) * d
        )
        == 0
    )
    c = 1 - 2 / (3 + F(2, 10**6))
    assert c > F(1, 3) + F(4, 10**7) and F(7, 3) < 3
    assert F(4, 10**7) * 2000000 < 3
    panels = [check(b) for _, _, b, *_ in past(54, "rulers")["thresholds"]]
    for r in (33, 34):
        b = EXPLICIT[r]
        missing = sorted(set(range(1, r + 1)) - set(chain.from_iterable(b)))
        panels.append(check(b + [[x] for x in missing]))
    return {"kernels": checks, "layouts": panels, "coefficient": str(c)}
