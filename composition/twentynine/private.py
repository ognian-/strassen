"""Private adjacent labels give diagonal area measurements at arbitrary weights."""

from fractions import Fraction as F
from itertools import combinations
from math import lcm

from .projective import area, bracket, contract, signature, steps, work2_loops


def evaluate(loops, w, H):
    s = sum(H)
    p = [F(h, s) for h in H]

    def point(*ids):
        return tuple(
            F(h + w[i] * ids.count(i), s + sum(w[j] for j in ids))
            for i, h in enumerate(H)
        )

    def scale(i, j):
        return F(w[i] * w[j], 2 * (s + w[i] + w[j])) * (F(1, s + w[i]) + F(1, s + w[j]))

    def curve(t):
        return [v for i, j in zip(t, t[1:] + t[:1]) for v in [point(i), point(i, j)]]

    private = [(i + 1, i + 15) for i in range(14)]
    curves = [curve(t) for t in loops]
    den = lcm(*(x.denominator for loop in curves for v in loop for x in v))
    edges = [steps([tuple(int(x * den) for x in q) for q in t]) for t in curves]
    diag = []
    cosines = []
    for i, (a, b) in enumerate(private):
        assert tuple(loops[i][1:3]) == (a, b)
        assert all(
            not set((a, b)).intersection(loop) for j, loop in enumerate(loops) if i != j
        )
        prev, last = loops[i][0], loops[i][3 % len(loops[i])]
        coefficient = (
            (1 - p[a] - p[b]) * scale(a, b)
            + p[b] * scale(prev, a)
            + p[a] * scale(b, last)
        )
        assert coefficient > 0
        assert all(
            area(t, a, b) == coefficient * (i == j) for j, t in enumerate(curves)
        )
        diag.append(coefficient)
        x, y = [[v - u for v, u in zip(point(i), p)] for i in (a, b)]

        def dot(x, y):
            return sum(u * v / t for u, v, t in zip(x, y, p))

        cos2 = dot(x, y) ** 2 / (dot(x, x) * dot(y, y))
        assert dot(x, y) < 0 and cos2 == p[a] * p[b] / ((1 - p[a]) * (1 - p[b]))
        cosines.append(str(cos2))
    hits = 0
    for i, j in combinations(range(14), 2):
        path = sum(bracket(edges[i], edges[j]), [])
        word = private[i] + private[j]
        assert signature(path, word) == 24 * den**4 * diag[i] * diag[j]
        assert (
            signature(path, private[j] + private[i]) == -24 * den**4 * diag[i] * diag[j]
        )
        hits += 1
    return dict(
        dimension=len(H),
        denominator=den,
        area=list(map(str, diag)),
        cos2=cosines,
        pairs=hits,
    )


def run(times, inputs):
    result = []
    raw = list(work2_loops().values())
    for k in (41, 29):
        loops = raw if k == 41 else [(0, *contract(t)[1:3]) for t in raw]
        for w in [
            [1] * k,
            [1 + (i % 4) for i in range(k)],
            [1 + (i * i + 2 * i) % 17 for i in range(k)],
        ]:
            for bg in [[0] * k, [i % 3 for i in range(k)]]:
                mass = [F(x * (1 + 2 * y), 2) for x, y in zip(w, bg)]
                row = evaluate(loops, w, mass)
                assert evaluate(loops, [3 * t for t in w], [3 * t for t in mass]) == row
                result.append(row)
    return result
