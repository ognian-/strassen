"""Add one insurance instrument and apply an independently chosen separator."""

from ..forty.fox import covers, old
from ..forty.clocks import witness, split, f
from ..thirtynine.common import get as control
from ..fortyone.common import get
from itertools import combinations
from fractions import Fraction as F
from math import lcm


def direction(X, Y):
    i, j, k, _, _, score, s, t = min(get("clocks"), key=lambda r: F(r[5]))
    ws = [witness(), split(0, 1), split(1, 3)]

    def vec(x, y):
        return [
            sum(x[u] * y[v] for u, v in {(a - 1, b - 1), (b - 1, a - 1)})
            for a, b in f.x.f.MONOMIALS
        ]

    g = next(q for key, sign, q in control("clocks")["banks"] if key == i)
    _, _, _, a, b = next(t for r, d, t in g if (r, d) == (2 * j, 2 * j + 1))
    u, y, w, z, _ = ws[j]
    v, _, h, *_ = ws[k]
    x, q = X, Y
    L = [(1 - x) * a0 + x * F(sum(u), sum(v)) * a1 for a0, a1 in zip(u, v)]
    R = [(1 - q) * a0 + q * F(sum(w), sum(h)) * a1 for a0, a1 in zip(w, h)]
    out = [a * left - b * r for left, r in zip(vec(L, y), vec(R, z))]
    D = lcm(*(x.denominator for x in out))
    return [i, j, k, score, s, t], [int(x * D) for x in out]


def run(times, inputs):
    H, cuts, banks = covers()

    from .common import get as control41

    olddata = control41("fox")
    base = max(olddata["positive"], key=lambda r: (min(F(t[0]) for t in r[1]), r[0]))
    _, _, _, _, x, y = olddata["vertex"]
    a, b = F(x), F(y)
    result = []
    samples = [(a, b), (0, 0), (1, 0), (0, 1), (1, 1)]
    samples += [
        (a + F(i, 1000), b + F(j, 1000))
        for i in (-1, 0, 1)
        for j in (-1, 0, 1)
        if i or j
    ]
    for X, Y in samples:
        if not (0 <= X <= 1 and 0 <= Y <= 1):
            continue
        _, w = direction(F(X), F(Y))

        def read(B):
            return sorted(abs(old.f.x.x.dot(row, w)) for row in B)

        added = {k: read(old.extra([H[k]])) for k in base[0]}
        offers = []
        for i, S in enumerate(banks):
            scores = read(old.f.bank() + old.extra(sorted(S)))[-5:]
            for lost in range(3):
                for surviving in combinations(base[0], 6 - lost):
                    z = sorted(
                        scores + sum((added[k] for k in surviving if H[k] not in S), [])
                    )
                    offers.append((F(z[-5], z[-1]), i, lost, surviving, z[-5], z[-1]))
        winners = []
        for lost in range(3):
            r, *rest = min(t for t in offers if t[2] == lost)
            winners.append([str(r), *rest])
        result.append([str(X), str(Y), winners])
    return dict(purchase=base, results=result)
