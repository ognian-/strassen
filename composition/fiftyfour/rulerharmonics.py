"""Exact margins for the short-window positivity test on sets of distances."""

from fractions import Fraction as F
from itertools import accumulate, pairwise

from sympy import expand, symbols

from ..fortyseven.common import get


def T(x):
    return x * (x + 1) // 2


def constants(L):
    P = L + 1
    E = Z = 0
    for d in range(1, L + 1):
        for i in [1] if d == 1 else [d - 1, d]:
            w = 2 * (L + 1 - d)
            if i == 1:
                Z += 10 * w
            else:
                E += w * T(i - 1) * 10
                P += w * T(i - 1) * (10 * i + 11)
    budget = F(P, 7000) + F(E, 10**8) + F(Z, 10000)
    margin = (L + 1) * (L * F(21, 100) - 1)
    return [L, P, E, Z, str(budget), str(margin), str(margin - budget)]


def finite(bins, L):
    # Rebuild the induced runs and the nested sets of interval lengths.
    edges = [x + y for b in bins for x, y in pairwise(b)]
    h = len(edges)
    r = sum(map(len, bins))
    S = set(range(1, r + 1))
    top = range(r - h + 1, r + 1)
    t = sum(x not in top for b in bins for x in b[1:] + b[:-1])
    D = h * (2 * r + 1 - 3 * h) // 2
    loss = 2 * sum(top) - sum(edges)
    assert t * t <= 2 * loss <= 2 * D
    runs = []
    for b in bins:
        end = False
        for g in b:
            if g in top:
                if not end:
                    runs.append([])
                runs[-1].append(g)
            end = g in top
    P = len(runs)
    assert P <= t
    surplus = []
    for i in range(2, L + 1):
        for b in runs:
            x = list(accumulate(b, initial=0))
            for j in range(len(x) - i):
                v = x[j + i] - x[j]
                assert v not in S
                S.add(v)
        J = r + (i - 1) * h
        extra = sum(S) - T(len(S))
        assert 0 <= J - len(S) <= T(i - 1) * P
        assert 0 <= extra <= T(i - 1) * (D + J * P)
        surplus.append([i, J - len(S), extra])
    return [r, h, t, D, P, surplus]


def run(times, inputs):
    # The cumulative surplus bound before counting missing windows.
    r, h, D, i = symbols("r h D i")

    def tri(x):
        return x * (x + 1) / 2

    J = r + (i - 1) * h
    lhs = tri(r) + D + (tri(i) - 1) * (tri(r) - tri(r - h) + D) - tri(J)
    rhs = tri(i - 1) * (h * (2 * r + 1 - 3 * h) / 2 + 3 * D) + i * (2 - i) * D
    assert expand(lhs - rhs) == 0
    # pi < 22/7 and cos(x) >= 1-x^2/2 on the small phase range.
    pi = F(22, 7)
    e = F(1, 10**8)
    bound = 3 * pi * (e + F(3, 10000))
    cosine = 1 - bound**2 / 2
    assert cosine * 2 / (3 * pi) > F(21, 100)
    assert 2 * e < F(1, 7000) ** 2
    assert 1 - 2 / (3 + 2 * e) > F(1, 3) + F(4, 10**9)
    c = [constants(L) for L in range(5, 11)]
    assert F(c[1][-1]) > 0
    samples = [finite(w, 6) for r, n, w, *_ in get("rulers", inputs)["thresholds"]]
    return {"phaseLimit": str(bound), "budgets": c, "nested": samples}
