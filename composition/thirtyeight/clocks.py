"""Exact edge feasibility and a larger library of positive pairs."""

from ..thirtyseven.planes import kernel, rank, f, split, witness
from ..thirtyseven.clocks import extra
from .common import past
from fractions import Fraction as F
from itertools import combinations
from functools import cache
from math import gcd


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def form(M, x, y):
    return dot(x, [dot(r, y) for r in M])


def matrix(q):
    M = [[0] * 6 for i in range(6)]
    for (r, s), v in zip(f.x.f.MONOMIALS, q):
        M[r - 1][s - 1] = M[s - 1][r - 1] = v * (1 + (r == s))
    return M


def edge(a, b):
    # The two rank-two images span four dimensions independently of gain.
    assert rank(a) == rank(b) == 2
    q = [x + y for x, y in zip(a, b)]
    assert rank(q) == 4
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    N = list(kernel(matrix(q)))
    lines = []
    for P in planes:
        (co,) = kernel([[dot(c, v) for v in P] for c in N])
        lines.append([dot(co, h) for h in zip(*P)])
    out = []
    for i, j in combinations(range(3), 2):
        H = list(kernel([lines[i], lines[j]]))
        eq = [(form(matrix(a), c, d), form(matrix(b), c, d)) for c in H for d in H]
        for (x, y), (z, w) in combinations(eq, 2):
            if x * w != y * z:
                out.append([i, j, "independent"])
                break
        else:
            assert any(u * v >= 0 and (u or v) for u, v in eq), eq
            out.append([i, j, "same sign"])
    return out


@cache
def crossings(a, b):
    if a == b:
        return ()
    return tuple(
        (u // g, v // g)
        for u, v in [(abs(b), abs(a))]
        if (g := gcd(u, v)) and u and v and a * b < 0
    )


def optimize(A, B):
    candidates = set()
    for (a, b), (c, d) in combinations(list(zip(A, B)) + [(0, 0)], 2):
        for s in (-1, 1):
            candidates.update(crossings(a + s * c, b + s * d))

    def ratio(u, v):
        z = sorted(abs(u * a + v * b) for a, b in zip(A, B))
        return F(z[-5], z[-1])

    first, last = ratio(1, 0), ratio(0, 1)
    best = min((ratio(u, v), u, v) for u, v in candidates)
    return [
        str(min(first, last, best[0])),
        best[0] <= min(first, last),
        str(best[0]),
        *best[1:],
    ]


def run(times, inputs):
    seeds = past(32, "net")["supports"]
    ws = [witness(), split(0, 1), split(1, 3)]

    def product(u, y):
        return [
            sum(u[i] * y[k] for i, k in {(r - 1, s - 1), (s - 1, r - 1)})
            for r, s in f.x.f.MONOMIALS
        ]

    rays = [product(v, y) for u, a, w, b, q in ws for v, y in [(u, a), (w, b)]]
    mixed = []
    for j in range(3):
        third = ws[(j + 1) % 3][-1]
        mixed.extend(
            [edge(rays[2 * j], third), edge([-x for x in rays[2 * j + 1]], third)]
        )
    out = []
    for i, s, g in past(36, "clocks"):
        bank = f.bank() + extra(sorted((a, b, h) for (a, b, _), h in zip(seeds[i], s)))
        readings = [[dot(r, v) for r in bank] for v in rays]
        rows = []
        for a, b in combinations(range(6), 2):
            price = optimize(tuple(readings[a]), tuple(-x for x in readings[b]))
            if a // 2 == b // 2:
                assert F(price[0]) == F(g[a // 2][2][0])
            rows.append([a, b, price])
        out.append([i, s, rows])
    return dict(edges=mixed, banks=out)
