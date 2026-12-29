"""Minimum installed menus on the ten-bit physical decoder."""

from collections import Counter
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
from sympy import Matrix

from ..fiftysix.wirepivot import menu
from .closing import compile_solver


def reduced():
    B, V = menu()
    W = np.vstack((B, V))
    assert W.shape == (66, 16)
    U = sorted(set(np.flatnonzero(W.any(1)).tolist()) - {7, 8, 52, 53})
    assert np.array_equal(W[[8, 7, 53, 52]], np.eye(16, dtype=int)[[14, 15, 14, 15]])
    assert (
        len(U) == 39
        and np.array_equal(W[U, 0], W[U, 14])
        and np.array_equal(W[U, 0], W[U, 15])
    )
    assert U[:14] == [i for i in range(16) if i not in (7, 8)]
    return W, U, W[U, :14]


def text(M):
    return " ".join(map(str, M.flat)) + "\n"


def minor(X):
    """Integer determinant and, at determinant one up to sign, inverse."""
    n = len(X)
    X = [list(h) + [int(i == j) for j in range(n)] for i, h in enumerate(X)]
    z = 1
    for i in range(n):
        if not X[i][i]:
            j = next(j for j in range(i + 1, n) if X[j][i])
            X[i], X[j] = X[j], X[i]
        p = X[i][i]
        for j in range(i + 1, n):
            r = X[j][i]
            X[j][i + 1 :] = [
                (x * p - y * r) // z
                for x, y in zip(X[j][i + 1 :], X[i][i + 1 :], strict=True)
            ]
        z = p
    if abs(z) != 1:
        return abs(z), None
    Y = np.zeros((n, n), int)
    for i in reversed(range(n)):
        Y[i] = (X[i][n:] - np.array(X[i][i + 1 : n], int) @ Y[i + 1 :]) // X[i][i]
    return 1, Y


def rows(word):
    return [i for i in range(39) if word >> i & 1]


def exact(M, mask):
    A = rows(mask)
    assert len(A) == 15
    a = M[A]
    d, I = minor(a[:14].tolist())
    if d != 1:
        return d, None
    assert np.array_equal(a[:14] @ I, np.eye(14, dtype=int))
    f = np.r_[a[14] @ I, -1]
    if (abs(f) != 1).any():
        return 0, None
    L = np.column_stack((I, np.zeros(14, int)))
    Z = L[None, :, :] - (L.T * f[:, None])[:, :, None] * f[None, None, :]
    assert not np.diagonal(Z, axis1=0, axis2=2).any()
    assert (Z @ (49 * a) == 49 * np.eye(14, dtype=int)).all()
    return 1, (Z, f)


def full(W, U, M, mask, j):
    A = [U[k] for k in rows(mask)]
    Z, f = exact(M, mask)[1]
    V = A + [8, 7, 53, 52]
    lost = [j if k >= 15 else k for k in range(19)]
    H = np.zeros((19, 16, 19), int)
    H[:, :14, :15] = Z[lost]
    for k in range(19):
        for i in (0, 1):
            t = 15 + i + (2 if k == 15 + i else 0)
            H[k, 14 + i, t] = 1
            H[k, 0, t] = -1
    assert not np.diagonal(H, axis1=0, axis2=2).any()
    assert (H @ (49 * W[V]) == 49 * np.eye(16, dtype=int)).all()
    R = np.zeros((3, 19), int)
    R[0, :15] = f
    R[1, [15, 17]] = [1, -1]
    R[2, [16, 18]] = [1, -1]
    assert not (R @ W[V]).any() and np.all(abs(R).sum(0) == 1)
    return {
        "addresses": V,
        "spares": [A[j], 53, 52],
        "relations": R.tolist(),
        "worst": int(abs(H).max()),
        "caps": abs(H).max((1, 2)).tolist(),
        "largest": H[int(np.argmax(abs(H).max((1, 2))))].tolist(),
    }


def survey(data):
    W, U, M = reduced()
    census = Counter()
    records = []
    best = {}
    charges = Counter()
    for line in data.splitlines():
        if line.startswith("end "):
            counts = list(map(int, line.split()[1:]))
            break
        tag, z = line.split()
        assert tag == "candidate"
        mask = int(z)
        d, a = exact(M, mask)
        census[d] += 1
        if d != 1:
            continue
        Z, _f = a
        caps = abs(Z).max((1, 2)).tolist()
        ids = rows(mask)
        changes = 14 - sum(i < 14 for i in ids)
        charges[changes, max(caps)] += 1
        records.append([mask, changes, max(caps), min(caps)])
        for k, r in enumerate(caps):
            cost = changes + int(ids[k] < 14)
            v = (max(caps), r, mask, k)
            if cost not in best or v < best[cost]:
                best[cost] = v
    assert sum(census.values()) == counts[-1] and len(records) == len(
        {t[0] for t in records}
    )
    return {
        "projected": U,
        "initial_index": abs(int(Matrix(M[:14]).det())),
        "filtered": counts,
        "minors": sorted(census.items()),
        "prices": [[u, v, n] for (u, v), n in sorted(charges.items())],
        "profiles": [[k, *v] for k, v in sorted(best.items())],
        "schemes": [full(W, U, M, u, v) for _, (m, r, u, v) in sorted(best.items())],
        "records": sorted(records),
    }


def run(times, inputs):
    begin = perf_counter()
    _, _, M = reduced()
    with TemporaryDirectory() as d:
        solver = compile_solver(d, "_wirecircuit")
        data = check_output([solver], input=text(M), text=True)
    times["binary_and_ternary"] = perf_counter() - begin
    return survey(data)
