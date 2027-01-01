"""Unknown survivors of a line of projective queries, including null probes."""

from collections import Counter
from itertools import combinations

import numpy as np

from ..fortyseven.common import past
from ..sixtyone.spinorplanes import L
from ._write import emit


def decode(v):
    return np.array([complex(x, y) for x, y in v])


def run():
    E = np.eye(8, dtype=complex)
    one, a, b, w, p, *_ = E
    u, v = a + 1j * b, a - 1j * b
    z = np.einsum("i,ijk,k->j", u, L, p)
    labels = np.array([decode(h) for h, *_ in past(63, "pivotpre")["labels"]])
    output = []
    controls = []
    for s in (-2, 1, 1j, 0, 1 - 1j):
        F = E + 2 * s * (np.outer(w, u) - np.outer(u, w)) - 2 * s**2 * np.outer(u, u)
        B = np.einsum("hi,ijk->hjk", labels @ F, L)
        D = F @ B @ F.T
        output.append(D @ np.array([v, p, z]).T)
        M = F @ np.einsum("i,ijk->jk", v @ F, L) @ F.T
        assert np.array_equal(M @ one, v) and not np.any(M @ v)
        controls.append(int(np.count_nonzero(M @ v)))

    def wedge(x, y):
        return x[:, :, None] * y[:, None, :] - y[:, :, None] * x[:, None, :]

    def plucker(points):
        X, Y = points.transpose(2, 0, 1)
        W = wedge(X, Y).reshape(len(X), 64)
        # When both returned vectors lie on the same line keep a vector
        # on this line instead of the zero exterior product.
        codim = np.any(W, axis=1)
        line = np.where(np.any(X, axis=1)[:, None], X, Y)
        rank = np.any(line, axis=1).astype(int) + codim
        W[~codim, :8] = line[~codim]
        return rank, W

    reports = []
    for col in (1, 2):
        levels = []
        history = []
        for r in output:
            P = r[:, :, [0, col]]
            D, V = plucker(P)
            assert np.max(np.abs(V)) < 1000000
            counts = Counter(map(int, D))
            levels.append([counts[0], counts[1], counts[2]])
            for u0, v0 in ((-3, 4), (1, 1j)):
                d, X = plucker(P @ np.array([[u0, v0], [1, 1]]))
                assert np.array_equal(D, d)
                assert np.array_equal(X[D == 2], V[D == 2] * (u0 - v0))
                assert not np.any(wedge(X[D == 1], V[D == 1]))
            for old, W in history:
                assert np.all((D != old) | np.any(wedge(V, W), axis=(1, 2)))
            history.append((D, V))
        reports.append([col, levels, len(labels) * len(list(combinations(history, 2)))])
    return {"span": reports, "bad": controls}


if __name__ == "__main__":
    emit(run)
