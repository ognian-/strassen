"""Sharp read capacities with one erasure. Column and row arithmetic over Z."""

from math import gcd

import numpy as np


def integral(k):
    """Shortest balanced path after contraction at odd data counts."""
    assert k >= 1
    n = k + (k & 1)
    X = np.zeros((n + 1, n), dtype=np.int64)
    H = np.zeros((n, n + 1), dtype=np.int64)
    j = np.arange(n + 1)
    for i in range(n):
        X[i : i + 2, i] = 1
        X[0, i] -= 1
        X[n, i] -= 1
        H[i] = ((j <= i) ^ (j % 2 == 1)) * (-1 if i & 1 else 1)
    if n != k:
        assert np.all(H[1:, 1] == H[1:, n])
        X[n] += X[1]
        X = np.delete(X[:, 1:], 1, 0)
        H = np.delete(H[1:], 1, 1)
    return X, H


def higher(d):
    """Balanced size d sets on 2d symbols. Sender is scaled by d."""
    assert d >= 2
    n = 2 * d
    I = np.eye(n - 1, dtype=np.int64)
    H = np.zeros((n - 1, n), dtype=np.int64)
    H[:, :d] = 1
    X = np.zeros((n, n - 1), dtype=np.int64)
    X[1] = (d - 1) * I[0] - I[1 : d + 1].sum(axis=0)
    for j in range(d, n):
        i = j - d + 1
        H[i, 1] -= 1
        H[i, j] += 1
        X[j] = X[1] + d * (I[i] - I[0])
    for j in range(2, d):
        i = d + j - 1
        H[i, j] -= 1
        H[i, d] += 1
        X[j] = X[d] - d * (I[i] - I[0])
    X[0] = d * I[0] - X[1:d].sum(axis=0)
    return X, H


def verify(X, H, scale):
    n, k = X.shape
    assert H.shape == (k, n)
    assert np.array_equal(H @ X, scale * np.eye(k, dtype=np.int64))
    assert not X.sum(axis=0).any()
    # H_j - H_je * 1 has the same response, for each lost coordinate e.
    nz = np.count_nonzero(H, axis=1)
    assert np.array_equal(np.abs(H.sum(axis=1)), nz)
    assert np.abs(H).max() == 1
    peak = int(max(max(nz), n - min(nz)))
    total = int(2 * (nz * (n - nz)).sum())
    return [k, n, scale, peak, int(np.count_nonzero(X, axis=0).max()), total]


def receipt(k, c):
    if k <= c:
        return [k, c, 1, 1, []]
    cheap = (k + c - 1) // (2 * c) + 1
    cost = (k - 1) // (2 * c) + 2
    assert cheap <= cost <= cheap + 1
    return [
        k,
        c,
        cheap,
        cost,
        []
        if cost == cheap
        else [p for p in (2, 3, 5, 7, 13, 137) if gcd(p, cheap) != 1],
    ]


def run(times, inputs):
    sizes = [*range(1, 44), 51, 52, 53, 78, 136, 137, 156, 272, 273, 274, 364]
    paths = []
    for k in sizes:
        item = verify(*integral(k), 1)
        assert item[3] == receipt(k, 1)[3] and item[4] <= 4
        paths.append(item)
    balanced = []
    for d in [*range(2, 30), 40, 79, 137, 182]:
        item = verify(*higher(d), d)
        assert item[3] == receipt(2 * d - 1, 1)[2]
        balanced.append(item)
    targets = [
        receipt(k, c) for k in (8, 16, 24, 32, 40, 48, 156, 1092) for c in range(1, 6)
    ]
    return {"paths": paths, "balanced": balanced, "targets": targets}
