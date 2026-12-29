"""Sparse unit elimination and independent keys for the address experiment."""

from collections import defaultdict
from heapq import heappop, heappush
from itertools import combinations
from math import gcd

import numpy as np
from sympy import Matrix

from ..fiftyfive.ulamrank import smith
from ..fiftysix.siteaddress import table


def minor(rows):
    """Fraction-free elimination, returning rank and a nonzero maximal minor."""
    B = [list(map(int, row)) for row in rows]
    n, m = len(B), len(B[0])
    r = 0
    d = 1
    for j in range(m):
        p = next((i for i in range(r, n) if B[i][j]), None)
        if p is None:
            continue
        B[r], B[p] = B[p], B[r]
        t = B[r][j]
        for i in range(r + 1, n):
            a = B[i][j]
            B[i][j] = 0
            for k in range(j + 1, m):
                B[i][k], rem = divmod(B[i][k] * t - a * B[r][k], d)
                assert not rem
        d = t
        r += 1
        if r == n:
            break
    return r, abs(d)


def bounded(rows):
    """Diagonalize modulo a multiple of all invariant factors."""
    r, D = minor(rows)
    A = [[int(v) % D for v in x] for x in rows]
    terms = []
    while len(terms) < r:
        occupied = next(
            ((i, j) for i, a in enumerate(A) for j, v in enumerate(a) if v), None
        )
        if occupied is None:
            terms.extend([D] * (r - len(terms)))
            break
        i, j = occupied
        A[i], A[0] = A[0], A[i]
        for a in A:
            a[0], a[j] = a[j], a[0]
        while True:
            x = A[0]
            for i, y in enumerate(A[1:], 1):
                if not y[0]:
                    continue
                q = y[0] // x[0]
                A[i] = [(v - q * u) % D for u, v in zip(x, y, strict=True)]
                if A[i][0]:
                    A[i], A[0] = x, A[i]
                    break
            else:
                j = next((k for k in range(1, len(x)) if x[k] % x[0]), None)
                if j is None:
                    # Clear row by the isolated column, leaving the tail unchanged.
                    terms.append(gcd(x[0], D))
                    A = [a[1:] for a in A[1:]]
                    break
                x[j] %= x[0]
                for a in A:
                    a[j], a[0] = a[0], a[j]
    for j in range(1, len(terms)):
        for i in range(j, 0, -1):
            x, y = terms[i - 1 : i + 1]
            g = gcd(x, y)
            terms[i - 1 : i + 1] = [g, x // g * y]
    return terms


def exact(A):
    """Smith factors after integral unit pivots on the short remaining rows."""
    n, m = A.shape
    support = [{} for _ in range(n)]
    inverse = [set() for _ in range(m)]
    for i, j in zip(*A.nonzero(), strict=True):
        support[int(i)][int(j)] = int(A[i, j])
        inverse[int(j)].add(int(i))
    heap = []

    def push(i):
        if any(abs(x) == 1 for x in support[i].values()):
            heappush(heap, (len(support[i]), i))

    for i in range(n):
        push(i)
    pivots = 0
    while heap:
        length, i = heappop(heap)
        a = support[i]
        if len(a) != length:
            continue
        ops = [(len(inverse[j]), j) for j, x in a.items() if abs(x) == 1]
        if not ops:
            continue
        _, p = min(ops)
        pivots += 1
        for j in a:
            inverse[j].remove(i)
        for k in sorted(inverse[p]):
            b = support[k]
            q = a[p] * b[p]
            for j, u in a.items():
                v = b.get(j, 0) - q * u
                if v:
                    b[j] = v
                    inverse[j].add(k)
                else:
                    del b[j]
                    inverse[j].remove(k)
            push(k)
        assert not inverse[p]
        support[i] = {}
    remain = [x for x in support if x]
    J = [i for i in range(m) if inverse[i]]
    if not J:
        return m - pivots, []
    B = [[r.get(j, 0) for j in J] for r in remain]
    terms = bounded(B) if max(len(B), len(J)) > 28 else smith(Matrix(B))
    return m - pivots - len(terms), [v for v in terms if v != 1]


def resolve(D, Y):
    first = {}
    diffs = []
    for i, q in enumerate(Y):
        a = first.setdefault(q, i)
        if a != i:
            diffs.append(D[:, i] - D[:, a])
    return exact(np.stack(diffs, axis=1)) if diffs else (0, [])


def setup(n, marks, weights):
    v = [0] * n
    for i, j in zip(marks, weights, strict=True):
        v[i] = j
    return tuple(v)


def subset(weights):
    values = defaultdict(list)
    for k in range(len(weights) + 1):
        for S in combinations(range(len(weights)), k):
            values[sum(weights[i] for i in S)].append(list(S))
    return len(values), [v for v in values.values() if len(v) > 1]


def profile(n, marks, weights):
    T, _masks, C, D, allowed = table(n // 2)
    v = setup(n, marks, weights)
    Y = (np.arange(n) * (sum(weights) + 1) + v)[T].sum(axis=1)
    K, ids = np.unique(Y, return_inverse=True)
    U = np.zeros((len(K), C.shape[1]), dtype=int)
    np.add.at(U, ids.ravel(), C)
    return {
        "classes": len(K),
        "primitive": exact(U),
        "raw": resolve(D, Y),
        "restricted": resolve(D[:, allowed], Y[allowed]),
        "subset": subset(weights),
    }
