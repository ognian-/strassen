"""Simultaneous changes to both golden lists."""

from collections import Counter
from itertools import permutations, product

import numpy as np

from ..fiftynine.pentagon import H, R, S, legs, pairs, phi, residual
from ._write import emit


def relocate(w, p, t):
    new = tuple(w[i] for i in p)
    f = dict(
        zip(
            (*w, *[i for h in pairs(w) for i in h]),
            (*new, *[i for h in pairs(new) for i in h]),
            strict=True,
        )
    )
    f[0] = 0
    return tuple(
        [[v[next(k for k in f if f[k] == i)] for i in range(16)] for v in A]
        for A in legs(w, t)
    )


def run():
    orders = list(permutations(range(5)))
    rows = []
    for a, b in product((phi, phi.conj()), repeat=2):

        def terms(w, p, t):
            X, Y = relocate(w, p, t)
            h = max(abs(k) for v in X + Y for z in v for k in z.pair())
            return [
                [(X[i][j] * Y[k][j]).pair() for j in range(16)]
                for i, k in (
                    [(i, i) for i in range(5)] + list(product(range(5, 7), repeat=2))
                )
            ], h

        L, U = zip(*(terms(R, p, a) for p in orders), strict=True)
        M, V = zip(*(terms(S, p, b) for p in orders), strict=True)
        A, B = np.asarray(L, dtype=np.int64).transpose(3, 0, 1, 2).reshape(2, -1, 16)
        C, D = np.asarray(M, dtype=np.int64).transpose(3, 0, 1, 2).reshape(2, -1, 16)
        Z = np.array([[H(i, j) for j in range(16)] for i in range(16)])
        X = (A @ Z @ C.T + B @ Z @ D.T).reshape(120, 9, 120, 9)
        Y = (A @ Z @ D.T + B @ Z @ (C + D).T).reshape(120, 9, 120, 9)
        goal = np.array([1] * 6 + [0, 0, 1])
        fail = (X != 5 * np.outer(goal, goal)[None, :, None, :]) | (Y != 0)
        wins = np.argwhere(~fail.any(axis=(1, 3)))
        keep = []
        for i, j in wins:
            assert not residual(relocate(R, orders[i], a), relocate(S, orders[j], b))
            keep.append([orders[i], orders[j]])
        rows.append(
            [
                a.pair(),
                b.pair(),
                max(U),
                max(V),
                keep,
                sorted(Counter(map(int, fail.sum(axis=(1, 3)).flat)).items()),
            ]
        )
    return rows


if __name__ == "__main__":
    emit(run)
