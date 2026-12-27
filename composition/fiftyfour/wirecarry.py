"""A minimum-price recorded decoder whose last colour needs a carry."""

from itertools import combinations, product
from math import comb
from random import Random

import numpy as np

from ..wire_powers import transform, weights


def left(M, mod=7):
    n = len(M.T)
    A = np.column_stack([M, np.eye(len(M), dtype=int)]) % mod
    used = []
    rows = np.arange(len(A))
    for j in range(n):
        pos = np.flatnonzero(A[j:, j] % 7)
        if not len(pos):
            return None
        v = j + pos[0]
        used.append(int(rows[v]))
        rows[[j, v]] = rows[[v, j]]
        A[[j, v]] = A[[v, j]]
        A[j] = A[j] * pow(int(A[j, j]), -1, mod) % mod
        z = A[:, j].copy()
        z[j] = 0
        A = (A - z[:, None] * A[j]) % mod
    B = A[:n, n:]
    assert np.array_equal(B @ M % mod, np.eye(n))
    return B, used


def letters(patterns=((2, 2, 2), (3, 3))):
    # The complete Theory 150 array in row, direction, level order.
    pts = list(product(range(7), repeat=3))
    pairs = list(product(range(1, 7), repeat=2))
    E = np.array(
        [
            [
                7 * int((x + a * y + d * z) % 7 == h) - 1
                for a, d in pairs
                for h in range(6)
            ]
            for x, y, z in pts
        ]
    )
    F = np.array(transform(6, 3))
    U = np.array(transform(6, 3, True))
    assert np.array_equal(F @ U, np.eye(216))
    W = np.array(weights(7, 2))
    scales = 7 ** W.flatten()
    A = E @ F.T
    assert not (A % scales).any()
    C = A // scales
    G = E.reshape(343, 36, 6)
    R = ((G + G.sum(axis=2, keepdims=True)).reshape(343, 216) @ U * scales).T
    assert np.array_equal(R @ C, 7**4 * np.eye(216))
    L0, _ = left(C, 7**4)
    L = (
        L0.astype(object)
        + ((np.eye(216, dtype=int) - L0 @ C) // 7**4).astype(object) @ R
    )
    assert np.array_equal(L @ C, np.eye(216))
    q = np.array([1, 7, 7, 7, 7, 7])
    levels = q[:, None] * np.array(transform(6, 1, True)).T
    n = 0
    for sizes in patterns:
        assert sum(sizes) == 6
        for base, m in enumerate(sizes * 6):
            j = sum((sizes * 6)[:base])
            data = E[:, 6 * j : 6 * (j + m)]
            B = np.array([[comb(i % 6, l) for i in range(j, j + m)] for l in range(m)])
            # Invert the consecutive Pascal minor using integer row operations.
            inv = np.array(
                [
                    [(-1) ** (t - l) * comb(t, l) if l <= t else 0 for t in range(m)]
                    for l in range(m)
                ]
            )
            shift = j % 6
            # Ordinary unit triangular shift. B = shift_matrix times B_0.
            D = np.array(
                [
                    [comb(shift, k - h) if k >= h else 0 for h in range(m)]
                    for k in range(m)
                ]
            )
            Y = D - np.eye(m, dtype=int)
            V = inv.copy()
            for _ in range(m - 1):
                V = inv - V @ Y
            assert np.array_equal(V @ B, np.eye(m))
            cols = np.zeros((m * 6, 216), dtype=int)
            # Direction order (0,l) and level h. Keep a constant and
            # 7 times the indicators for every nonzero letter.
            for i, h in product(range(m), range(6)):
                for l in range(m):
                    k = int(i > 0) + int(h > 0) - int(W[l, h])
                    t = int(i == l) if i == 0 else V[i, l]
                    if t:
                        assert k >= 0
                        cols[6 * i + h, 6 * l + h] = t * 7**k
            M = np.eye(m, dtype=int) * 7
            M[0, :] = 1
            assert np.array_equal((cols @ L) @ data, np.kron(M, levels))
            for t in range(m):
                Q = data[:, 6 * t : 6 * t + 6]
                A = Q @ np.array(transform(6, 1)).T
                assert not (A % q).any()
                assert np.array_equal((A // q) @ levels, Q)
                n += 6
    return {"readback_columns": n, "normalized_max": int(abs(L).max())}


def bank():
    R = list(product(*([range(2)] * 9 + [range(3)])))
    M = np.array(R)
    b = M[:, :9].T
    t = np.array([(M[:, 9] == i).astype(int) for i in (1, 2)])
    u = np.ones((1, len(R)), dtype=int)
    rows = np.vstack(
        [
            u,
            b,
            t,
            *[b[i] * b[j] for i, j in combinations(range(9), 2)],
            *[q * h for q, h in product(b, t)],
        ]
    )
    assert rows.shape == (66, 1536)
    return R, rows


def split(A, S):
    rng = Random(705410)
    remain = sorted(set(range(A.shape[1])) - set(S))
    for trial in range(1, 1001):
        rng.shuffle(remain)
        batches = [remain[i : i + 66] for i in range(0, len(remain), 66)]
        if all(left(A[:, g]) is not None for g in batches):
            return batches, trial
    raise ArithmeticError("no complete draw")


def corrected(B, copies=10):
    # The individual indicators supply a 7^copies diagonal correction.
    assert 2 < copies <= 10
    L, pivots = left(B, 7 ** (copies - 2))
    E = L @ B
    D = (E - np.eye(len(L), dtype=int)) // 7 ** (copies - 2)
    assert np.array_equal(49 * E - 7**copies * D, 49 * np.eye(len(L), dtype=int))
    return {
        "pivots": pivots,
        "largest_inverse": int(abs(L).max()),
        "largest_correction": int(abs(D).max()),
    }


def run(times, inputs):
    words, A = bank()
    S = [j for j, w in enumerate(words) if w[-1] == 0 and sum(w) in (1, 8)]
    C = A[:, S]
    # Signed dependence modulo seven. Dropping a column restores full rank.
    h = C[1:10].sum(axis=0)
    assert len(S) == 18 and set(h) == {1, 8}
    assert not (C @ np.where(h == 1, 1, -1) % 7).any()
    assert left(C) is None and left(C[:, :-1]) is not None
    F = (h - 1) // 7
    assert np.array_equal(49 * F, 7 * (h - 1))
    batches, t = split(A, S)
    assert sorted(S + [i for batch in batches for i in batch]) == list(range(1536))
    assert len(batches) == 23
    witnesses = [corrected(A[:, g]) for g in batches] + [corrected(np.vstack([C, F]))]
    # Product identity for the high-cost coordinate corrections.
    for n in (2, 3):
        H = 7 * np.eye(n, dtype=int)
        H[0, :] = 1
        V = np.eye(n, dtype=int)
        V[0] = [7] + [-1] * (n - 1)
        assert np.array_equal(V @ H, 7 * np.eye(n, dtype=int))
    return {
        "draw": t,
        "basis": batches,
        "last": S,
        "rank_without": 17,
        "readbacks": witnesses,
        "physical": letters(),
        "wire": 24,
        "records": 36**10,
        "block_words": 18**9 * 12,
        "price_per_block": 66 * sum(range(1, 24)) + 18 * 24,
    }
