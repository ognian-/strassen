"""Frames for the binary equality R + k = 7a and for one isolated entry."""

from collections import Counter
from functools import cache
from itertools import product
from math import factorial, prod

import numpy as np
from sympy import Matrix, eye

from ..fiftythree._pairing import coefficients, gl, pack
from ..fiftythree.rigidboxes import evaluation, target
from ._veronese import AXES, J, build
from .editbound import binary_rank

TRIPLES = tuple(15 ^ (1 << i) for i in range(4))
ANCHORS = TRIPLES + (6, 9)


@cache
def seven(s):
    """Fixed signed short representatives for every binary pair."""
    A = {x: eye(1) for x in AXES[:3]}
    for v in product((-1, 0, 1), repeat=4):
        if pack(v) != s or next(x for x in v if x) != 1:
            continue
        R = Matrix(2, 2, v).T
        if abs(R.det()) != 1:
            continue
        if not all(any(tuple(k * R * J * Matrix(x)) in A for k in (-1, 1)) for x in A):
            continue
        P, _, _, _ = build([R], A, A)
        assert tuple(P[-1][0]) == v
        return P
    raise ValueError("use an invertible binary label")


def direct(anchors):
    P = []
    for j, s in enumerate(anchors):
        Z = np.eye(2 * len(anchors), dtype=int)[2 * j : 2 * j + 2]
        for x, n, w in seven(s):
            P.append(
                (
                    x.copy(),
                    (n.reshape(2, 2) @ Z).flatten(),
                    (w.reshape(2, 2) @ Z).flatten(),
                )
            )
    return P


def exact(m, edits):
    T = target(m)
    for i, t in enumerate(edits):
        T[t, (t % 2) * m + i, (t // 2) * m + i] = 0
    return T


def groupmat(P, start=0, full=False):
    G = {}
    for s, n, w in P:
        p = pack(s)
        if full and p not in ANCHORS:
            continue
        a, b = [t.reshape(2, -1)[:, start:].flatten() for t in (w, n)]
        G[p] = (G.get(p, 0) + np.outer(a, b)) % 2
    return G


def flat(G):
    return tuple((s, pack(T.flatten())) for s, T in sorted(G.items()) if T.any())


def vector(t, n):
    return np.array([t >> i & 1 for i in range(n)], dtype=int)


def independent(C):
    """Return column indices spanning the binary column space."""
    cols = []
    for j in range(C.shape[1]):
        if binary_rank(C[:, cols + [j]]) > len(cols):
            cols.append(j)
    return cols


def factors(G):
    P = []
    for s, T in sorted(G.items()):
        I = independent(T)
        if not I:
            continue
        C = T[:, I]
        B = coefficients(C, T)
        assert np.array_equal(C @ B % 2, T)
        P.extend(
            (vector(s, 4), b.copy(), w.copy()) for b, w in zip(B, C.T, strict=True)
        )
    return P


def binary(P, edits):
    m = len(P[0][1]) // 2
    assert len(P) * 2 + 2 * len(edits) == 7 * m
    assert np.array_equal(evaluation(P) % 2, exact(m, edits))


def unordered(h):
    return gl(h) // factorial(h)


def choose(n, k):
    return prod(2**n - 2**i for i in range(k)) // gl(k)


def sizes(d, h):
    t = Counter()
    for s, n in zip(ANCHORS, h, strict=True):
        if n:
            for v, _, _ in seven(s):
                t[pack(v)] += n
    for i, e in enumerate(d):
        t[1 << i] -= e
    assert min(t.values(), default=0) >= 0
    return +t


def profiles(s, n=6):
    if n == 1:
        yield (s,)
    else:
        for i in range(s + 1):
            for other in profiles(s - i, n - 1):
                yield (i, *other)


def count(d, h):
    """For fixed labelled edits d and fixed full-label multiplicities h."""
    d = tuple(d)
    m = 2 * sum(h)
    assert len(d) == 4 and len(h) == 6
    f = gl(m - sum(d))
    x = 1
    orbits = 1
    for i in range(6):
        if i >= 4:
            x *= gl(h[i])
            continue
        s = h[i] - d[i]
        if s < 0:
            return (0, 0, 0, 0)
        t = 0
        g = 0
        for u in range(min(s, d[i ^ 1]) + 1):
            for v in range(min(s - u, d[i ^ 2]) + 1):
                n = s - u - v
                b = choose(d[i ^ 1], u) * choose(d[i ^ 2], v)
                mult, r = divmod(gl(s), gl(n) << (n * (u + v) + u * v))
                assert r == 0
                t += b * mult
                g += b
        x *= gl(s)
        f *= t
        orbits *= g
    groups, r = divmod(f, x)
    assert r == 0
    splits = gl(m - sum(d)) // x
    lists = groups * prod(unordered(z) for z in sizes(d, h).values())
    return orbits, groups, splits, lists


def summarize(d, slack):
    rows = []
    for add in profiles(slack):
        h = [x + y for x, y in zip(add, (*d, 0, 0), strict=True)]
        rows.append(count(d, h))
    return [sum(c) for c in zip(*rows, strict=True)]
