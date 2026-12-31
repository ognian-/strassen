"""Minimum installed cost preserving every distance decision after a lost input."""

from itertools import combinations

import numpy as np

from ..fiftyeight.weightname import U, base, mirror, population
from ._units import pack
from .punctures import score
from .together import masks


def histories(points):
    ids = {x: i for i, x in enumerate(points)}

    def pos(n, s, h):
        return [
            ids[tuple(base()[n][mirror(30, s + t * h * a)] for a in U)]
            for t in range(1, 31)
        ]

    A = np.array([pos(21, s, 1) for s in range(30)], np.int32)
    B = np.array([pos(22, t, g) for t in range(30) for g in U], np.int32)
    L = np.repeat(A, len(B), axis=0)
    R = np.tile(B, (len(A), 1))
    return L, R


def candidates(s, low):
    if s < 8 * low:
        return
    q = s - 8 * low
    shifts = [[U.index(a * t % 30) for a in U] for t in U[1:]]
    for v in combinations(range(q + 7), 7):
        a = (-1, *v, q + 7)
        w = tuple(a[j + 1] - a[j] - 1 + low for j in range(8))
        if all(w <= tuple(w[i] for i in g) for g in shifts):
            yield w


def search(low, points, X, L, R):
    rules = []

    def learn(v):
        code = X @ v
        H = (code[L] != code[R]) @ (1 << np.arange(30))
        keep = H < 0
        for m in masks():
            keep |= H & m == m
        if keep.all():
            return None
        j = int(np.argmin(keep))
        drop = []
        for m in masks():
            b = m & ~int(H[j])
            drop.append((b & -b).bit_length() - 1)
        return j, sorted(set(drop))

    def test(w):
        for i in [-1, *(k for k, x in enumerate(w) if x)]:
            v = w.copy()
            if i >= 0:
                v[i] = 0
            error = learn(v)
            if error is not None:
                j, drop = error
                M = X[L[j, drop]] - X[R[j, drop]]
                if i >= 0:
                    M[:, i] = 0
                M = M[np.any(M != 0, axis=1)]
                assert len(M) and not (M @ w).any()
                rules.append((i, j, drop, M))
                return False
        return True

    counts = []
    for s in range(8 * low, 22):
        V = np.array(list(candidates(s, low)), dtype=np.int64)
        n = len(V)
        k = 0
        best = []
        while len(V):
            if k < len(rules):
                V = V[(V @ rules[k][3].T != 0).any(axis=1)]
                k += 1
                continue
            if test(V[0]):
                best.append(V[0].tolist())
                V = V[1:]
        counts.append([s, n, len(rules), len(best)])
        if best:
            W = best[0]
            direct = []
            for j in range(-1, 8):
                v = W.copy()
                if j >= 0:
                    v[j] = 0
                r = score(points, v, masks())
                assert r["equal"]
                direct.append(r["size"])
            return {
                "minimum": s,
                "all": best,
                "sizes": direct,
                "counts": counts,
                "proof": [[i, j, D] for i, j, D, M in rules],
            }
    raise ArithmeticError("no winner below 22")


def run(times=None, inputs=None):
    points = population()
    a = pack()
    X = np.array([[a[v] for v in z] for z in points], np.int64)
    L, R = histories(points)
    return [search(low, points, X, L, R) for low in (0, 1)]
