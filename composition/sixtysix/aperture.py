"""Both product signs and all pair traces in exact three-law clocks."""

from itertools import combinations as choose

from ..sixtyfive.aperture import frame, jet, matrices, price
from ._write import emit


def run():
    import numpy as np

    from ..sixtyone.aperture_transport import table

    E = np.eye(3, dtype=int)
    C = np.roll(E, 1, axis=0)
    B = C.T
    S = np.diag([1, -1, -1])
    D = C @ S
    W = table()[1:4, 5:, 4].T
    A = []
    for z in [C, D]:
        t = E, B, z
        assert all(np.array_equal(W @ r, r) for r in t)
        P = [int(np.trace(x.T @ y)) for x, y in choose(t, 2)]
        A.append([P, int(np.trace(B @ z))])
    assert A == [[[0] * 3, 3], [[0] * 3, -1]]
    T = []

    def clock(R, d, v, a, b, sign=1, tail=False):
        f = np.array([0] * v + [a, b])
        U = np.convolve(f, f)
        X = np.zeros((len(U), 3), dtype=int)
        X[0, 0] = 1
        X[: len(f), 1] = f
        X[:, 2] = sign * U
        if tail:
            X[v:] *= -1
        w = [0] * d + [2, -3, 1]
        return np.array(
            [np.pad(w, (0, len(U) - 1)), *[np.convolve(w, y) for y in (R @ X.T)]]
        )

    for v in [1, 2, 5]:
        for d in [0, 4]:
            P = clock(C, d, v, 2, 3)
            Q = clock(D, d, v, -2, -3)
            first = int(np.flatnonzero((P != Q).any(axis=0))[0])
            assert first == 2 * v + d
            assert np.array_equal(P, clock(D, d, v, -2, -3, -1))
            assert np.array_equal(P, clock(D, d, v, 2, 3, tail=True))
            T.append([v, d, first, P.T.tolist()])
    return {
        "traces": A,
        "rotations": [q.tolist() for q in (E, B, C, D)],
        "motion": T,
        "frames": [
            [frame(n), k, price(n, k + 2, 100)]
            for k, n in [(1, 301), (2, 401), (3, 502)]
        ],
        "control": jet(),
        "measured": matrices(),
    }


if __name__ == "__main__":
    emit(run)
