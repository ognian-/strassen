"""Exact interpolation within one positive physical plane at fixed gains."""

from fractions import Fraction as F
from itertools import combinations
from ..thirtyeight.clocks import dot, f, extra, split, witness
from .common import get, past


def minimum(A, B):
    # Lower envelope of fifth / largest over the entire unit segment.
    lines = [(x, y - x) for x, y in zip(A, B)]
    cuts = {F(0), F(1)}
    for (a, b), (c, d) in combinations(lines + [(0, 0)], 2):
        for s in (-1, 1):
            if b != s * d:
                t = F(s * c - a, b - s * d)
                if 0 < t < 1:
                    cuts.add(t)

    def score(t):
        values = sorted(abs(t.denominator * a + t.numerator * b) for a, b in lines)
        return F(values[-5], values[-1])

    points = sorted((score(t), t) for t in cuts)
    v = score(F(0))
    return [
        str(v),
        str(points[0][0]),
        str(points[0][1]),
        len(cuts),
        str(min((t for z, t in points if z < v), default=None)),
    ]


def run(times, inputs):
    seeds = past(32, "net")["supports"]
    ws = [witness(), split(0, 1), split(1, 3)]

    def vec(x, y):
        return [
            sum(x[i] * y[j] for i, j in {(a - 1, b - 1), (b - 1, a - 1)})
            for a, b in f.x.f.MONOMIALS
        ]

    assert all(min(u + y + w + z) > 0 for u, y, w, z, _ in ws)
    out = []
    for i, s, g in get("clocks")["banks"]:
        bank = f.bank() + extra(sorted((a, b, h) for (a, b, _), h in zip(seeds[i], s)))

        def read(x, y):
            return [dot(row, vec(x, y)) for row in bank]

        for j, (u, y, w, z, _) in enumerate(ws):
            old = next(t for a, b, t in g if (a, b) == (2 * j, 2 * j + 1))
            _, hit, _, a, b = old
            assert hit
            L = read(u, y)
            R = read(w, z)
            for k, (v, *_) in enumerate(ws):
                if j == k:
                    continue
                T = read(v, y)
                A = [sum(v) * (a * x - b * r) for x, r in zip(L, R)]
                B = [sum(u) * a * t - sum(v) * b * r for t, r in zip(T, R)]
                row = minimum(A, B)
                assert F(row[0]) == F(old[0])
                out.append([i, j, k, a, b, *row])
    return out
