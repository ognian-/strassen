"""Positive losses for possible connected components. Integer row certificates."""

from functools import cache
from itertools import combinations
from math import gcd

from ._section import E, P, groups

S = tuple(63 - i for i in reversed(E))
SLOTS = tuple(
    tuple(j for k in p for j in (E + (k,) if k.bit_count() == 3 else E) if (j & k) == j)
    for p in P
)


def columns(c):
    if c.bit_count() == 3:
        return tuple(max(0, (k & c).bit_count() - 1) for k in S)
    return tuple(int(k & c == c) for k in S)


V = {c: columns(c) for c in range(1, 64) if c.bit_count() <= 3}


def symmetry(r):
    # First changed single has increased. The possible second change
    # is also individually marked. All other axes can be permuted.
    out = []
    for g in groups:
        if g[1] == 1 and (r == 1 or g[2] == 2):
            out.append(
                (
                    [P.index(tuple(sorted(g[e] for e in w))) for w in P],
                    [S.index(g[x]) for x in S],
                )
            )
    return out


def reps(r):
    G = symmetry(r)
    for i in range(len(P)):
        for j in range(len(P)):
            if any((p[i], p[j]) < (i, j) for p, _ in G):
                continue
            perms = [q for p, q in G if p[i] == i and p[j] == j]
            for a, b in combinations(range(15), 2):
                if any((min(q[a], q[b]), max(q[a], q[b])) < (a, b) for q in perms):
                    continue
                for d in [1, -1] if r == 2 else [0]:
                    yield i, j, (a, b), d


def reduce(rows):
    # Fraction-free elimination with row gcd removal.
    A = list(rows)
    k = 0
    for j in range(len(rows[0])):
        p = next((x for x in range(k, len(A)) if A[x][j]), None)
        if p is None:
            continue
        A[k], A[p] = A[p], A[k]
        if A[k][j] < 0:
            A[k] = tuple(-x for x in A[k])
        u = A[k]
        for i, v in enumerate(A):
            if k != i and v[j]:
                w = tuple(u[j] * x - v[j] * y for x, y in zip(v, u))
                g = gcd(*w)
                A[i] = tuple(x // g for x in w) if g > 1 else w
        k += 1
    return A[:k]


@cache
def eqs(i, j, d):
    L = (1,) + ((2,) if d else ()) + SLOTS[i] + SLOTS[j]
    W = (1,) + ((d,) if d else ()) + (-1,) * len(SLOTS[i]) + (1,) * len(SLOTS[j])
    return tuple(tuple(s * V[c][k] for s, c in zip(W, L)) for k in range(15))


def obstruction(i, j, t, d):
    A = eqs(i, j, d)
    for k, row in enumerate(A):
        if k not in t and (min(row) >= 0 or max(row) <= 0) and any(row):
            return "sign"
    R = reduce([row for k, row in enumerate(A) if k not in t])
    if any(min(u) >= 0 for u in R):
        return "row"
    if any(all(a + b >= 0 for a, b in zip(u, v)) for u, v in combinations(R, 2)):
        return "sum"
    return "residual"
