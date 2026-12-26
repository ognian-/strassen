"""Classify height-one bases and all common intact frames of three like pairs."""

from collections import Counter
from itertools import combinations, product

import numpy as np

from ._paired import pack


def binary(A):
    return tuple(sorted(pack(x) for x in A.T))


def normal_column(x):
    return x * (1 if x[np.flatnonzero(x)[0]] > 0 else -1)


def normal(A):
    return np.column_stack(sorted((normal_column(x) for x in A.T), key=pack))


def code(A):
    return tuple(map(int, A.flat))


def inverse(A):
    a, b, c = A
    U = np.column_stack([np.cross(x, y) for x, y in [(b, c), (c, a), (a, b)]])
    d = int(a @ U[:, 0])
    assert np.array_equal(A @ U, d * np.eye(3))
    return U, d


def enumerated():
    """Look at all triples of projective signed columns, even determinant +/-3."""
    v = [
        np.array(t)
        for t in product((0, 1, -1), repeat=3)
        if any(t) and next(q for q in t if q) == 1
    ]
    good = []
    binary_classes = set()
    stats = Counter()
    for P in combinations(v, 3):
        A = normal(np.column_stack(P))
        U, d = inverse(A)
        if d % 2 == 0:
            continue
        binary_classes.add(binary(A))
        V = U * d % 4
        ok = not (V == 2).any()
        stats[abs(d), ok] += 1
        if ok:
            V[V == 3] = -1
            assert np.array_equal(A @ V, np.eye(3))
            good.append((A, V))
    assert len(good) == 97 and len(binary_classes) == 28
    return sorted(good, key=lambda t: (binary(t[0]), code(t[0]))), stats


def representatives(good):
    D = {}
    for A, B in good:
        D.setdefault(binary(A), (A, B))
    orbit = {
        code(normal(np.diag(d) @ A))
        for A, B in D.values()
        for d in product((1, -1), repeat=3)
    }
    assert orbit == {code(A) for A, B in good}
    return D


def signs(X, Y):
    """Orient both intact and edited coordinates on a spanning forest."""
    P = np.ones(6, dtype=int)
    block = list(range(6))
    for i, j in zip(*np.nonzero(X)):
        v, w = block[i], block[j + 3]
        if v == w:
            continue
        if X[i, j] * P[i] * P[j + 3] < 0:
            P[[k for k in range(6) if block[k] == w]] *= -1
        block = [v if t == w else t for t in block]
    return P[:3, None] * X * P[3:], P[3:, None] * Y * P[:3]


def choices(D, X, T, U):
    A, B = D[binary(X @ T)]
    # Restore the column order required by XT, before any relative signs.
    permutation = [list(map(pack, A.T)).index(pack(x)) for x in (X @ T).T]
    W, V = A[:, permutation], B[permutation, :]
    rows = {}
    for d in product((1, -1), repeat=2):
        H = np.diag((*d, 1))
        M, N = signs(W @ H @ U, T @ H @ V)
        assert np.array_equal(M @ N, np.eye(3)) and np.array_equal(M % 2, X % 2)
        rows[code(M)] = (M, N)
    return rows


def run(times, inputs):
    good, stats = enumerated()
    D = representatives(good)
    pool = {}
    groups = []
    for i, (A, _) in enumerate(D.values()):
        for j, (T, U) in enumerate(D.values()):
            rows = choices(D, A.T, T, U)
            for k, (X, Y) in rows.items():
                if k not in pool:
                    pool[k] = (len(pool), X, Y)
            groups.append([i, j, *sorted(pool[k][0] for k in rows)])
    assert len(pool) == 541 and len(groups) == 784
    return {
        "bases": [[A.tolist(), B.tolist()] for A, B in good],
        "binary": [list(t) for t in D],
        "inverses": [[d, int(ok), n] for (d, ok), n in sorted(stats.items())],
        "frames": [[X.tolist(), Y.tolist()] for _, X, Y in pool.values()],
        "choices": groups,
    }
