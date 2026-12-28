"""Dyadic lag prices on the integral reflection-odd lattice."""

from collections import Counter
from itertools import combinations
from time import perf_counter

import numpy as np
from sympy import Matrix

from ..lvi_pilot.calibration import chart, lengths
from ._oriented import board, hnf, record


def readings(m):
    n = 2 * m
    masks, A, *_ = board(m)
    f = chart(n + 3)
    # Compare modular products with the first coincident pair on every input.
    L = np.array([lengths(f, int(x), n) for x in masks])
    return masks, A[masks], L


def group(A, Y):
    labels, j = np.unique(Y, return_inverse=True)
    x = np.zeros((len(labels), A.shape[1]), dtype=np.int64)
    np.add.at(x, j.reshape(-1), A)
    hit = np.any(x, axis=1)
    return labels[hit], x[hit]


def window(masks, A, L, k):
    _, W = group(A, masks % (1 << k))
    # Equality as Z-modules. Each observed bin is a sum of word cells.
    _, back = np.unique(np.minimum(L, k + 3), axis=0, return_inverse=True)
    _, rows = group(A, back.reshape(-1))
    by_gap = A[masks < 1 << k]
    assert hnf(rows) == hnf(W) == hnf(by_gap)
    return W


def pair(A, L, s, t, n):
    u, v = np.minimum(L[:, [s - 1, t - 1]], n).T
    key, values = group(A, u * 64 + v)
    return [[int(x // 64), int(x % 64)] for x in key], values


def descend(A):
    """Choose small rows until a full minor appears, then single exchanges."""
    d = A.shape[1]
    order = sorted(range(len(A)), key=lambda i: (int(abs(A[i]).sum()), i))
    rows, idx = Matrix.zeros(0, d), []
    for i in order:
        add = rows.col_join(Matrix([A[i].tolist()]))
        if add.rank() != len(idx) + 1:
            continue
        idx.append(i)
        rows = add
        if len(idx) == d:
            break
    assert len(idx) == d
    allrows = Matrix(A.tolist())
    trace = []
    while True:
        D = int(rows.det())
        trace.append(abs(D))
        X = rows.inv()
        if abs(D) == 1:
            assert X * rows == Matrix.eye(d)
            return idx, trace, [[int(x) for x in v] for v in X.tolist()]
        choices = allrows * (X * D)
        price, i, j = min(
            (abs(int(choices[i, j])), i, j)
            for i in range(len(A))
            for j in range(d)
            if choices[i, j]
        )
        if price >= abs(D):
            return idx, trace, None
        idx[j] = i
        rows = allrows[idx, :]


def panel(m):
    n = 2 * m
    masks, A, L = readings(m)
    d = A.shape[1]
    assert all(not len(group(A, col)[1]) for col in L.T)
    windows = [record(window(masks, A, L, k)) for k in range(n + 1)]
    costs = []
    for k in range(m, n + 1):
        choices = []
        for s, t in combinations(range(1, n), 2):
            if t >= k:
                choices.append([s, t, 0, []])
                continue
            _, Z = pair(A, L, s, t, k + 3)
            rank, smith = record(Z)
            choices.append([s, t, rank, smith])
        best = max(p[2] for p in choices)
        w = next((p for p in choices if p[2] == best and not p[3]), None)
        costs.append(
            {
                "digits": k,
                "precision": k + 3,
                "best_unit": w,
                "ranks": sorted(Counter(p[2] for p in choices).items()),
                "all": choices,
            }
        )
    assert windows[m] == [0, []] and all(
        x[0] < d for x in windows[: (n - 2 if m == 7 else 8)]
    )
    critical = n + 3 - 2 if m == 7 else 11
    # At twelve slots the critical prefix has only eight positions.
    if m == 6:
        assert windows[7] == [1, []] and windows[8] == [2, []]
    bins, Y = pair(A, L, 1, 2, critical)
    assert record(Y) == [d, []]
    idx, trace, Z = descend(Y)
    return {
        "slots": n,
        "single_rank": 0,
        "windows": windows,
        "pairs": costs,
        "pair12": {
            "n": critical,
            "bins": [bins[i] for i in idx],
            "raw_rows": Y[idx].tolist(),
            "determinants": trace,
            "inverse": Z,
        },
    }


def run(times, inputs):
    result = {}
    for m in (6, 7):
        stamp = perf_counter()
        result[2 * m] = panel(m)
        times[str(2 * m)] = perf_counter() - stamp
    return result
