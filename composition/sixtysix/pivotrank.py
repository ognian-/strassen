"""Lift only the sparse parity projections using all old scalar readings."""

from collections import Counter
from itertools import combinations

from ..sixtyfour.pivotodd import inputs, np, past
from ._write import emit


def run():
    _, H, P, T, C, I, _y, J = next(r for r in inputs() if r[0] == 26)
    pairs = past(66, "pivotpairs")["triples"]
    supports = sorted(
        {tuple(sorted(x + y)) for x, y in combinations(pairs, 2) if not set(x) & set(y)}
    )
    # Simultaneous rank test of all local supports
    z = np.array([I + [J[t] for t in s] for s in supports])
    A = C[:, z].transpose(1, 2, 0).copy() % 101
    m, n, d = A.shape
    rank = np.zeros(m, dtype=int)
    for k in range(d):
        avail = (A[:, :, k] != 0) & (np.arange(n)[None, :] >= rank[:, None])
        j = np.argmax(avail, axis=1)
        w = np.flatnonzero(avail.any(axis=1))
        A[w, rank[w]], A[w, j[w]] = A[w, j[w]], A[w, rank[w]]
        R = A[w, rank[w]]
        A[w] = (A[w] * R[:, None, k, None] - A[w, :, k, None] * R[:, None, :]) % 101
        A[w, rank[w]] = R
        rank[w] += 1
    stats = sorted((int(x), y) for x, y in Counter(rank).items())
    from ..sixtyfour.pivotodd import sign_tables

    R, U = past(61, "pivotmixed")["masks"][26]["groups"]
    T = sign_tables()

    def marks(h, i, j):
        return [16 * a + b for a in T[h][i] for b in T[h][j]]

    D = np.array([H[:, marks(1, i, j)] @ w for i, j, w in U])
    G = P[0][0][:4]
    Z = sorted(set(range(256)) - {k for i, j, w in R for k in marks(0, i, j)})
    B = D[:, G + Z] % 101
    for i in range(4):
        k = next(k for k in range(i, len(B)) if B[k, i])
        B[[i, k]] = B[[k, i]]
        X = B[i] * pow(int(B[i, i]), -1, 101) % 101
        B = (B - B[:, i, None] * X) % 101
        B[i] = X
    zero = [j for j, col in zip(Z, B[4:, 4:].T) if not col.any()]
    print(G, zero, flush=True)
    print(stats, flush=True)
    return {
        "zero": zero,
        "counts": stats,
        "survivors": [v for i, v in enumerate(supports) if rank[i] <= 8],
    }


if __name__ == "__main__":
    emit(run)
