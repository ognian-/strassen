"""Intersections forced by a positive half with independent terms."""

import itertools as it
from collections import Counter
from fractions import Fraction as Q
from functools import cache

from .twohalves import bad, diff, h, layouts, norm, polynomial, reduce, scalar, update


def comb(x, y):
    a, b = x
    c, d = y
    return a * c, a * d + b * c, b * d


def sub(x, y):
    return tuple(a - b for a, b in zip(x, y))


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def defect(x, y):
    i, j, z, A, B, _m = x
    a = 1 - h(i, y)
    b = h(z, y) - h(j, y)
    return tuple(a * v + b * u for u, v in zip(A, B))


def inc(x, y, u, P):
    return norm(
        sub(comb(defect(x, y), diff(0, u, P)), comb(defect(x, u), diff(0, y, P)))
    )


def annihil(x):
    i, j, z, A, B, _m = x
    return [((j, (1, 0)), (z, (1, 0))), ((i, A), (j, tuple(-v for v in B)))]


def cross(L, R):
    out = (0, 0, 0)
    for i, a in L:
        for j, b in R:
            out = add(out, tuple(h(i, j) * t for t in comb(a, b)))
    return norm(out)


def control(k):
    _A, _B, xx, yy = layouts(k)
    P = dict(zip((2, 4), [(0, 1), (1, -1)]))
    U = (2, 4) if k == 1 else (2, 6)
    constant = frozenset({Q(0), Q(1)} | ({Q(1, 2)} if k == 1 else set()))
    hist = Counter()
    for z in range(2, 16, 2):
        if z in U or z == 8:
            continue
        L, R = [], []
        for x in xx:
            T = update((), inc(x, U[0], z, P))
            if scalar(T, constant | bad((x,))):
                L.append((x, T))
        for y in yy:
            if y[0] == z:
                continue
            T = reduce(
                (), tuple(cross(((2, (1, -1)), (4, (0, -1))), C) for C in annihil(y))
            )
            if scalar(T, constant | bad((y,))):
                R.append((y, T))
        hist["X"] += len(L)
        hist["Y"] += len(R)

        for (x, t), (a, s) in it.combinations(L, 2):
            if x[0] == a[0] or x[-1] & a[-1]:
                continue
            V = reduce(t, s)
            f = constant | bad((x, a))
            if not scalar(V, f):
                continue
            hist["XX"] += 1

            for y, u in R:
                W = reduce(V, u)
                if not scalar(W, f | bad((y,))):
                    continue
                hist["XXY"] += 1
                W = reduce(W, (polynomial(x, y, k), polynomial(a, y, k)))
                if not scalar(W, f | bad((y,))):
                    continue
                hist["cells"] += 1
                W = reduce(
                    W,
                    tuple(
                        cross(b, c)
                        for i in [x, a]
                        for b in annihil(i)
                        for c in annihil(y)
                    ),
                )
                if not scalar(W, f | bad((y,))):
                    continue
                raise AssertionError((k, z, x, a, y, W))
    return hist


@cache
def vals(x, y):
    i, j, z, A, B, _m = x
    a = h(i, y)
    b = h(j, y) - h(z, y)
    return [
        tuple((1 - a) * v - b * u for u, v in zip(A, B)),
        tuple(a * u - h(j, y) * v for u, v in zip(A, B)),
        (h(j, y) + h(z, y), 0),
    ]


@cache
def vec(f, g):
    return tuple(comb(x, y) for x, y in zip(f, g))


def planes(k):
    A, _B, _xx, _yy = layouts(k)
    P = dict(zip((2, 4), [(0, 1), (1, -1)]))
    U = (2, 4) if k == 1 else (2, 6)
    constant = frozenset({Q(0), Q(1)} | ({Q(1, 2)} if k == 1 else set()))
    hist = Counter()
    for z in range(2, 16, 2):
        if z in U or z == 8:
            continue
        C = sorted(set(range(2, 16, 2)) - {8, z, *U})
        for X in A:
            T = reduce((), tuple(inc(x, U[0], z, P) for x in X))
            if scalar(T, constant | bad(X)):
                hist["allX"] += 1
                avoid = constant | bad(X)
                F = [tuple((h(2, y), -h(4, y) - h(2, y)) for y in range(16))]
                G = [tuple(diff(0, y, P) for y in range(16))]
                for x in X:
                    u, v, w = zip(*(vals(x, y) for y in range(16)))
                    F.extend([w, v])
                    G.append(u)
                equations = [vec(f, g) for f, g in it.product(F, G)]
                for R in it.combinations(C, 2):
                    for V in it.combinations(range(1, 16, 2), 4):
                        hist["instances"] += 1
                        d = T
                        J = R + V
                        for E in equations:
                            p = norm(tuple(map(sum, zip(*(E[y] for y in J)))))
                            d = update(d, p)
                            if not scalar(d, avoid):
                                break
                        else:
                            raise AssertionError((k, z, X, R, V, d))
    return hist
