"""Signed additions. For a surviving line retain a full real projection certificate."""

from collections import Counter
from itertools import combinations
from math import gcd

from ..thirty.separation import f, project
from .common import old


def kernel(rows):
    # integer echelon with content removal, exact back substitution
    piv = {}
    for v in rows:
        v = list(v)
        while any(v):
            i = next(i for i, x in enumerate(v) if x)
            if i not in piv:
                piv[i] = v
                break
            u = piv[i]
            v = [u[i] * a - v[i] * b for a, b in zip(v, u)]
            d = gcd(*v)
            if d > 1:
                v = [a // d for a in v]
    if len(piv) != 20:
        return 21 - len(piv), None
    q = [int(i not in piv) for i in range(21)]
    for i in sorted(piv, reverse=True):
        u = piv[i]
        h = -sum(a * b for a, b in zip(u, q))
        q = [a * u[i] for a in q]
        q[i] = h
        d = gcd(*q)
        q = [a // d for a in q]
    if next(a for a in q if a) < 0:
        q = [-a for a in q]
    assert all(not sum(a * b for a, b in zip(q, r)) for r in rows)
    return 1, tuple(q)


def extra(edges):
    return [[int(i == a) + s * int(i == b) for i in range(21)] for a, b, s in edges]


def audit(edges):
    bank = f.bank() + extra(edges)
    planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
    exceptions = []
    rays = {}
    address = {}
    hist = Counter()
    for cut in combinations(range(len(bank)), 4):
        rows = [r for i, r in enumerate(bank) if i not in cut]
        n = 21 - f.x.old.f.rank(rows, 1009)
        q = None
        if n:
            n, q = kernel(rows)
        if q and q not in rays:
            address[q] = len(rays)
            rays[q] = project(q, planes)
        if n:
            exceptions.append([cut, n, address[q] if q else -1])
            assert n == 1 and rays[q]
        hist[sum(i < 18 for i in cut), n] += 1
    return dict(
        rows=edges,
        hist=sorted(hist.items()),
        exceptions=exceptions,
        rays=list(rays.items()),
    )


def run(times, inputs):
    # Seven formerly mandatory coefficients. The path and cycle are distinct designs.
    v = [15, 6, 0, 16, 11, 3, 2]
    path = [(a, b, 1) for a, b in zip(v, v[1:])]
    result = []
    proof = old("repairs")["proofs"]
    for edges in (path + [(v[-1], v[0], 1)], path):
        for g, n, w in proof:
            assert sum(a in g or b in g for a, b, s in edges) >= n
        result.append(audit(edges))
    return result
