"""Negative chambers compactified by x+y+1 and a ray through the archived weights."""

from fractions import Fraction as F
from itertools import combinations, product

from .common import get


def run(times, inputs):
    A, B, C, D = get("jets")["planes"]

    def sumset(a, b):
        return sorted({tuple(x + y for x, y in zip(p, q)) for p, q in product(a, b)})

    U, V = sumset(A, D), sumset(B, C)

    def val(r, x):
        return sum(i * j for i, j in zip(r, x))

    def region(p):
        T = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
        for q in V:
            r = tuple(b - a for a, b in zip(p, q))
            H = []
            for x, y in zip(T, T[1:] + T[:1]):
                a, b = val(r, x), val(r, y)
                if a >= 0:
                    H.append(x)
                if a * b < 0:
                    H.append(tuple(F(a * j - b * i, a - b) for i, j in zip(x, y)))
            T = H
            if not H:
                break
        if not T:
            return
        m = tuple(map(sum, zip(*T)))
        if min(val(q, m) for q in V) > val(p, m):
            return [list(map(str, t)) for t in T]

    keep = [[p, h] for p in U if (h := region(p))]
    ray = set([F(0)])
    for p, q in combinations(U + V, 2):
        u, v = [r[1] + 2 * r[2] for r in (p, q)]
        if u != v and (h := F(q[0] - p[0], u - v)) >= 0:
            ray.add(h)

    def diff(t):
        return min(val(p, (1, t, 2 * t)) for p in U) - min(
            val(q, (1, t, 2 * t)) for q in V
        )

    log = []
    for t, h in zip(sorted(ray), sorted(ray)[1:] + [max(ray) + 1]):
        d = diff(t)
        s = (diff(h) - d) / (h - t)
        if not log or s != log[-1][-1]:
            log.append([t, d, s])
    return dict(planes=[U, V], negative=keep, ray=[list(map(str, t)) for t in log])
