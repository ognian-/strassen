"""Repeated Fourier amplitudes within one projected triple."""

import numpy as np

from ..sixtythree.scroll_modes import eliminate, evaluation, grid, mod
from ._write import emit
from .scroll_modes import ker, powers

LABELS = [[0, 29, 27, 27], [12, 24, 15, 32], [24, 20, 18, 21]]


def run():
    n = 1180
    y, w = grid(0, n)
    g = np.random.default_rng(12843).choice(331**2, n, replace=False)
    z, t = divmod(g, 331)
    H = {}
    T = {}
    for m in (8, 9):
        E = evaluation(w, m)
        a, b = eliminate(np.column_stack((E, np.eye(n))), E.shape[1])
        assert a == E.shape[1]
        T[m] = b

    def check(p, m, D, L, ixs):
        k = D - int(sum(L))
        if k not in H:
            cols = []
            aa = np.ones(n, dtype=int)
            for i in range(k + 1):
                bb = aa
                for _ in range(2 * k + 1 - i):
                    cols.append(bb)
                    bb = bb * t % 331
                aa = aa * z % 331
            H[k] = np.array(cols, dtype=float).T

        live = H[k]
        read = []
        for i in sorted(ixs, key=lambda x: m[x]):
            if m[i] not in T:
                continue
            assert np.all(p[i] <= L)
            u = np.ones(n, dtype=int)
            for j, a in enumerate(L - p[i]):
                for _ in range(a):
                    u = u * y[:, j] % 331
            b = ker(mod(T[m[i]] @ mod(u[:, None] * live)))
            read.append([int(i), b.shape[1]])
            if not b.shape[1]:
                break
            live = mod(live @ b)
        return [k, L.tolist(), read]

    rows = []
    for label in LABELS:
        p, m = powers(391, label)
        D = int(3 * m[0] + p[0].sum())
        assert np.all(3 * m + p.sum(1) == D)
        maxima = np.array([p[j::3].max(0) for j in range(3)])
        lx = np.maximum(maxima[2], np.minimum(maxima[0], maxima[1]))
        first = check(p, m, D, lx, list(range(2, 33, 3)))
        second = None
        if not first[-1][-1][-1]:
            second = check(
                p, m, D, maxima[:2].max(0), [i for i in range(33) if i % 3 != 2]
            )
        rows.append([label, D, first, second])
    return rows


if __name__ == "__main__":
    emit(run)
