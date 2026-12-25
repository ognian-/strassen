"""Recession cones for the three-location phase comparison."""

from collections import Counter
from itertools import product
from math import gcd

import numpy as np

from ._phase import control, digits, generate


def primitive(q):
    g = gcd(*q)
    return tuple(x // g for x in q) if g else (0, 0, 0)


def crossing(u, v):
    a, b, c = u
    x, y, z = v
    return primitive((b * z - c * y, c * x - a * z, a * y - b * x))


def rays():
    slopes = [v for v in product(range(3), repeat=3) if sum(v) <= 3]
    normals = {
        primitive(tuple(x - y for x, y in zip(u, v)))
        for u, v in product(slopes, repeat=2)
    }
    R = sorted({crossing(x, y) for x, y in product(normals, repeat=2)} - {(0, 0, 0)})
    return R


def analyze(P):
    R = rays()
    X = np.array([digits(j) for j in range(27)]) @ np.array(R).T
    assert np.abs(X).max() < 128
    X = X.astype(np.int8)

    def rates(G):
        masks = {tuple(k for k, c in t) for t in G}
        return np.min([np.max(X[list(t)], axis=0) for t in masks], axis=0)

    out = []
    hist = Counter()
    for marks, A, B in P:
        d = rates(A).astype(int) - rates(B)
        ok = np.flatnonzero(d > 0)
        if ok.size:
            best = max((int(d[j]) / sum(map(abs, R[j])), int(d[j]), R[j]) for j in ok)
            n = sum(map(abs, best[-1]))
            assert all(int(x) * n <= best[1] * sum(map(abs, t)) for x, t in zip(d, R))
            ties = [R[j] for j in ok if int(d[j]) * n == best[1] * sum(map(abs, R[j]))]
            out.append([marks, best[1], n, ties])
            hist[primitive((best[1], n))] += 1
    return {"rays": len(R), "positive": out, "rates": sorted(hist.items())}


def run(times, inputs):
    S, P = generate()
    return dict(unit=S, settings=len(P), faces=control(P), **analyze(P))
