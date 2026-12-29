"""Equality, overlapping recovery groups and the sign of a return."""

from collections import Counter
from itertools import product

import numpy as np
from sympy import Matrix


def local(d):
    # Two special vertices and a complete bipartite graph on the others
    # minus the distinguished positive vertex 2.
    n = 2 * d
    A = set(range(2, d + 1))
    first = A | {0}
    H = [first, A | {1}]
    pairs = [(3, j) for j in range(d + 1, n)] + [(i, d + 1) for i in range(4, d + 1)]
    H.extend((first - {i}) | {j} for i, j in pairs)
    H.append(set(range(n)))
    assert len(H) == n - 1
    return H


def paired(d, t, length=2):
    k = 2 * d - 2
    n = (k + 1) * length
    cur = length
    B = np.zeros((n, n), dtype=np.int64)
    for i in range(length):
        u = i
        v = (i + 1) % length
        links = {2: u, 0 if i == 0 else 3: v}
        J = []
        for j in range(2 * d):
            if j in links:
                J.append(links[j])
            else:
                J.append(cur)
                cur += 1
        for a, row in enumerate(local(d)):
            for h in row:
                B[(k + 1) * i + a, J[h]] = t if i == 0 and h == 0 else 1
    assert cur == n
    return B


def parities(Q, p):
    R = Q.T
    weights = Counter()
    for Y in product(range(p), repeat=len(Q)):
        if any(Y):
            val = int(np.count_nonzero((R @ Y) % p))
            weights[val] += 1
    assert all(v % (p - 1) == 0 for v in weights.values())
    return {i: v // (p - 1) for i, v in sorted(weights.items())}


def verify(d, length):
    k = 2 * d - 2
    B = paired(d, 2 - d, length)
    N = B.shape[0]
    M = Matrix(B)
    det = int(M.det(method="domain-ge"))
    assert abs(det) == 1
    inv = M.inv(method="DM")
    assert all(z.is_Integer for z in inv)
    data = [i for i in range(N) if i % (k + 1) < k]
    Q = B[k :: k + 1]
    X = np.array(inv, dtype=np.int64)[:, data]
    assert np.array_equal(B[data] @ X, np.eye(k * length, dtype=np.int64))
    assert not (Q @ X).any()
    h = B[data]
    g = Q[np.arange(k * length) // k]
    assert (np.count_nonzero(h, axis=1) == d).all()
    assert (np.count_nonzero(h - g, axis=1) == d).all()
    assert not ((h != 0) & (h - g != 0)).any()
    for t in range(N):
        A = h.copy()
        nz = A[:, t] != 0
        A[nz] -= g[nz]
        assert not A[:, t].any()
        assert np.array_equal(
            np.delete(A, t, 1) @ np.delete(X, t, 0), np.eye(k * length)
        )
    control = abs(int(Matrix(paired(d, 1, length)).det(method="domain-ge")))
    flip = abs(int(Matrix(paired(d, d - 2, length)).det(method="domain-ge")))
    assert (control, flip) == (d, 2 * d - 3)
    return {
        "budget": d,
        "spares": length,
        "rows": N,
        "check": 2 - d,
        "det": det,
        "unit_control": control,
        "flip": flip,
        "deletions": N * k * length,
        "writes": sorted(np.count_nonzero(X, axis=0).tolist()),
        "max_coefficient": int(np.abs(X).max()),
        "binary": parities(Q, 2),
        "ternary": parities(Q, 3),
        "example": [B.tolist(), X.tolist()] if (d, length) == (3, 2) else [],
    }


def run(times, inputs):
    return [
        verify(d, c)
        for d, c in [(3, 2), (3, 3), (3, 4), (4, 2), (5, 2), (6, 2), (7, 3), (11, 2)]
    ]
