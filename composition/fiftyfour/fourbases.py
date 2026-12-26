"""Ternary bases, modular inverses and the first layer of height-two exits."""

from collections import Counter
from itertools import combinations, product

import numpy as np

from .ternary import binary, code, normal


def adjugate(A):
    a, b, c, d = A.transpose(2, 0, 1)

    def cross(x, y, z):
        u, v, w = x[:, :3], y[:, :3], z[:, :3]
        return np.concatenate(
            [
                np.cross(v, w) * x[:, 3, None]
                + np.cross(w, u) * y[:, 3, None]
                + np.cross(u, v) * z[:, 3, None],
                -np.sum(np.cross(u, v) * w, axis=1)[:, None],
            ],
            axis=1,
        )

    V = np.stack(
        [cross(b, c, d), -cross(a, c, d), cross(a, b, d), -cross(a, b, c)], axis=1
    )
    det = (A[:, 0, :] * V[:, :, 0]).sum(1)
    assert np.all(A @ V == det[:, None, None] * np.eye(4, dtype=int))
    return det, V


def normalized(A):
    ids = ((1 << np.arange(4)) @ (A % 2)).argsort(axis=1)
    X = np.take_along_axis(A, ids[:, None, :], axis=2)
    # The first nonzero coordinate fixes the projective sign, even with a 2.
    s = np.sign(np.take_along_axis(X, (X != 0).argmax(axis=1)[:, None, :], axis=1))
    return X * s


def enumerate_columns():
    P = np.array(
        [
            v
            for v in product((0, 1, -1), repeat=4)
            if any(v) and next(t for t in v if t) == 1
        ]
    )
    A = P[np.array(list(combinations(range(40), 4)))].transpose(0, 2, 1)
    d, V = adjugate(A)
    odd = d % 2 == 1
    modular = odd & (V % 4 != 2).all(axis=(1, 2))
    exact = (abs(d) == 1) & (abs(V) <= 1).all(axis=(1, 2))
    ids = sorted({binary(M) for M in A[odd]})
    assert len(ids) == 840 and exact.sum() == 7313
    return A, d, V, modular, exact, ids


def orient(X, Y):
    e = np.ones(8, dtype=int)
    block = list(range(8))
    for i, j in zip(*np.nonzero(X)):
        v, w = block[i], block[j + 4]
        if v != w:
            if X[i, j] * e[i] * e[j + 4] < 0:
                e[[k for k in range(8) if block[k] == w]] *= -1
            block = [v if t == w else t for t in block]
    return e[:4, None] * X * e[4:], e[4:, None] * Y * e[:4]


def catalog(A, d, V, mod, good, ids):
    pool = {}
    slots = {s: i for i, s in enumerate(ids)}
    for k in np.flatnonzero(mod):
        order = np.argsort(
            [sum(int(z % 2) << i for i, z in enumerate(x)) for x in A[k].T]
        )
        X = A[k][:, order].T
        Y = (V[k][order] * d[k] % 4).T
        Y[Y == 3] = -1
        X, Y = orient(X, Y)
        assert np.array_equal(X @ Y % 4, np.eye(4))
        exact = np.array_equal(X @ Y, np.eye(4))
        assert exact == good[k]
        pool[code(X)] = [slots[binary(X.T)], int(exact), X.tolist(), Y.tolist()]
    return sorted(pool.values())


def encode(T):
    return [t.astype("b").tobytes() for t in T]


def adjacent(T):
    return [
        (i, j, z)
        for i in range(T.shape[1])
        for j in range(T.shape[1])
        if i != j
        for z in (1, -1)
    ]


def graph(T, ids):
    slots = {k: i for i, k in enumerate(ids)}
    index = {k: i for i, k in enumerate(encode(T))}
    assert len(index) == len(T)
    edges = [{} for _ in T]
    keys = np.array([slots[binary(M)] for M in T])
    missed = set(range(len(ids))) - set(map(int, keys))
    exits = {j: {} for j in sorted(missed)}
    for i, j, z in adjacent(T):
        U = T.copy()
        U[:, :, i] += z * U[:, :, j]
        masks = (1 << np.arange(4)) @ (U % 2)
        words = np.sort(masks, axis=1) @ np.array([4096, 256, 16, 1])
        for a, group in exits.items():
            word = ids[a] @ np.array([4096, 256, 16, 1])
            for k in np.flatnonzero(words == word):
                # Signed permutations on the right are free at a basis.
                N = normal(U[k])
                group[code(N)] = [N.tolist(), int(k), i, j, z]
        for k, r in enumerate(encode(normalized(U))):
            if r in index:
                edges[k][index[r]] = (i, j, z)
    assert all(k in edges[j] for k, L in enumerate(edges) for j in L)
    assert all(exits.values())
    home = index[encode([np.eye(4)])[0]]
    return keys, home, edges, {a: list(R.values()) for a, R in exits.items()}


def distances(home, edges, allowed):
    seen = {home: 0}
    Q = [home]
    for k in Q:
        for j in edges[k]:
            if j not in seen and allowed[j]:
                seen[j] = seen[k] + 1
                Q.append(j)
    return seen


def run(times, inputs):
    A, d, V, mod, good, ids = enumerate_columns()
    records = catalog(A, d, V, mod, good, ids)
    T = normalized(A[good])
    keys, home, edges, exits = graph(T, ids)
    depth = distances(home, edges, [True] * len(edges))
    assert len(depth) == len(T)
    assert {r[0] for r in records} == set(keys)
    assert {r[0] for r in records if r[1]} == set(keys)
    return {
        "graph": [len(edges), sum(map(len, edges)) // 2, max(depth.values())],
        "columns": len(A),
        "binary": [list(t) for t in ids],
        "frames": records,
        "determinants": [[int(k), n] for k, n in sorted(Counter(abs(d[mod])).items())],
        "boundary": [[j, len(L)] for j, L in exits.items()],
        "reachable": sorted(Counter(depth.values()).items()),
    }
