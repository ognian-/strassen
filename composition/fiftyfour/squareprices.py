"""Price every possible intact move on four distinct corner types."""

from fractions import Fraction as F

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from ._paired import canonical, groups
from ._writecost import bases, charges, junction
from .fourcolumns import C


def costs():
    _, X, Y = bases(4)
    X, Y = [Z.transpose(0, 2, 1) for Z in (X, Y)]
    E = canonical(C)
    D = {}
    for s, k in groups(E).items():
        n = len(k)
        _, T, V = bases(n)
        W0 = np.column_stack([E[i][2] for i in k]) % 2
        B0 = np.vstack([E[i][1] for i in k]) % 2
        L = junction(n)[1]
        r = len(T)
        A = np.zeros((len(X), r), int)
        P = np.zeros((len(X), 12, r), int)
        for start in range(0, len(X), 24):
            end = min(start + 24, len(X))
            part = slice(start, end)
            W = (W0 @ T)[None].repeat(end - start, axis=0) % 2
            B = (V @ B0)[None].repeat(end - start, axis=0) % 2
            for bit in (4, 12):
                W[:, :, bit : bit + 4] = X[part, None] @ W[:, :, bit : bit + 4] % 2
                B[:, :, :, bit : bit + 4] = (
                    B[:, :, :, bit : bit + 4] @ Y[part, None] % 2
                )
            price, common = charges(4, W, B)
            P[part] = common
            if n == 1:
                continue
            for x, w in enumerate(price, start):
                G = csr_matrix(
                    (w.ravel(), L.ravel(), np.arange(0, L.size + 1, L.shape[1])),
                    shape=(r, r),
                )
                assert (G != G.T).nnz == 0
                A[x] = dijkstra(G, indices=0).astype(int)
                assert np.all(A[x, :, None] <= A[x, L] + w)
                assert np.all(A[x, 1:] == (A[x, L] + w).min(1)[1:])
                assert A[x, 0] == 0 and w.min() > 0
        D[s] = A, P
    return D


def run(times, inputs):
    data = costs()
    G = junction(4)[1]

    # One possible split since every corner type has dimension one.
    def trial(r):
        total = np.zeros_like(G)
        for D, P in data.values():
            H = r.denominator * (D[:, None, :] - D[G]) - r.numerator * P
            total += H.max(axis=-1)
        x, a = map(int, np.unravel_index(total.argmax(), G.shape))
        y = int(G[x, a])
        p = [
            int((r.denominator * (D[x] - D[y]) - r.numerator * P[x, a]).argmax())
            for D, P in data.values()
        ]
        d, e, w = [
            int(sum(A))
            for A in zip(
                *[
                    (D[x, i], D[y, i], P[x, a, i])
                    for (D, P), i in zip(data.values(), p, strict=True)
                ]
            )
        ]
        assert int(total.max()) == (d - e) * r.denominator - w * r.numerator
        return total, [x, a, p, d, e, w]

    r = F(0)
    steps = []
    while True:
        M, v = trial(r)
        if M.max() <= 0:
            break
        r = F(v[-3] - v[-2], v[-1])
        steps.append([str(r), v])
    U, z = trial(F(1))
    assert np.all(U <= 0)
    return {
        "labels": list(data),
        "rate": str(r),
        "jumps": steps,
        "margin": U.tolist(),
        "worst": z,
    }
