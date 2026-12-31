"""Fixed unknown erasure in the clock or one-shot vector game."""

import numpy as np

from .together import masks


def price(pairs):
    if any(i == j for i, j, z in pairs):
        return None
    neighbors = [set() for _ in range(9)]
    for i, j, _ in pairs:
        neighbors[i].add(j)
        neighbors[j].add(i)

    def cover(k, B, i):
        if i == 9:
            return B
        for j, c in enumerate(B):
            if c.isdisjoint(neighbors[i]):
                v = cover(k, B[:j] + [c | {i}] + B[j + 1 :], i + 1)
                if v:
                    return v
        if len(B) < k:
            return cover(k, [*B, {i}], i + 1)

    for k in range(1, 10):
        C = cover(k, [], 0)
        if C:
            return [sorted(c) for c in C]


def study(w, X, L, R):
    W = np.tile(w, (9, 1))
    W[range(1, 9), range(8)] = 0
    Y = W @ X.T
    vectors = []
    exact = []
    short = []
    for i in range(9):
        for j in range(9):
            if i <= j:
                same = np.equal.outer(Y[i], Y[j])
                np.fill_diagonal(same, False)
                if same.any():
                    vectors.append([i, j, np.argwhere(same)[0].tolist()])
            H = (Y[i][L] != Y[j][R]) @ (1 << np.arange(30))
            keep = H < 0
            for m in masks():
                keep |= H & m == m
            if not keep.all():
                k = int(np.argmin(keep))
                exact.append([i, j, [k, int(H[k])]])
                for t, r in ((2, 1), (3, 2), (5, 3)):
                    Z = H % (1 << t)
                    bad = np.isin(Z, [a for a in range(1 << t) if a.bit_count() < r])
                    if bad.any():
                        k = int(np.argmax(bad))
                        short.append([i, j, [k, t, int(H[k])]])
                        break
    return {
        "weights": w,
        **{
            kind: {"partition": price(data), "conflicts": data}
            for kind, data in (("vectors", vectors), ("all", exact), ("early", short))
        },
    }
