"""Small exact commutative polynomial helpers. A monomial lists its factors in order."""

from collections import defaultdict
from functools import reduce
from itertools import combinations, combinations_with_replacement
from math import lcm

from sympy import Matrix, zeros


def prod(*factors):
    def two(a, b):
        r = defaultdict(int)
        for u, w in a.items():
            for v, z in b.items():
                r[tuple(sorted(u + v))] += w * z
        return {k: v for k, v in r.items() if v}

    return reduce(two, factors, {(): 1})


def mix(terms):
    out = defaultdict(int)
    for k, row in terms:
        for index, w in row.items():
            out[index] += k * w
    return {i: v for i, v in out.items() if v}


def linear(row):
    return {(i,): x for i, x in enumerate(row) if x}


def derivative(row, j):
    out = {}
    for mon, c in row.items():
        if j in mon:
            k = mon.index(j)
            out[mon[:k] + mon[k + 1 :]] = mon.count(j) * c
    return out


def substitute(row, variables):
    return mix((c, prod(*(variables[i] for i in mon))) for mon, c in row.items())


def kernel(moments, k):
    # All products pairing a degree-k monomial against a complementary monomial.
    cols = list(combinations_with_replacement(range(8), k))
    idx = {v: i for i, v in enumerate(cols)}
    data = {}
    for mon, c in moments.items():
        for v in set(combinations(mon, k)):
            z = list(mon)
            for i in v:
                z.remove(i)
            data.setdefault(tuple(z), {})[idx[v]] = c
    # Keep one representative per proportional row to reduce exact elimination.
    rows = set()
    for rec in data.values():
        u = min(rec)
        rows.add(tuple(rec.get(i, 0) / rec[u] for i in range(len(cols))))
    basis = Matrix(sorted(rows)).nullspace()
    return [{u: x for u, x in zip(cols, y, strict=True) if x} for y in basis]


def encode(M):
    M = Matrix(M)
    d = lcm(*(int(x.q) for x in M))
    return [d, [[int(d * y) for y in row] for row in M.tolist()]]


def polar(values, n=8):
    out = zeros(n, n)
    for i in range(n):
        out[i, i] = values[i]
    for v, (i, j) in zip(values[n:], combinations(range(n), 2), strict=True):
        out[i, j] = out[j, i] = (v - out[i, i] - out[j, j]) / 2
    return out
