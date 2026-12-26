"""Grouped integral lifts. Extract the two involutions from one matrix per label."""

from functools import cache
from itertools import product
from math import prod

import numpy as np

from ..fiftythree._pairing import gl as g
from ._paired import act, canonical, check, frame, groups


def gl_lifts(n, a):
    """Integer basis images mod 2^a, one prescribed binary reduction."""
    if n == 0 or a == 1:
        return 1
    return 2 ** (1 + (a - 1) * (n * n - 1))


@cache
def splits(n, a):
    if a == 1:
        return 1

    def gl(d):
        return g(d) * 2 ** ((a - 2) * d * d)

    return sum(
        gl(n) // prod(gl(i) for i in v)
        for v in product(range(n + 1), repeat=4)
        if sum(v) == n
    )


def number(d, a):
    return gl_lifts(sum(d), a) * prod(splits(n, a) for n in d)


def signed(corners, p, q):
    h = len(corners)
    F = []
    for z, (s, b, w) in enumerate(canonical(corners)):
        i, j = p[z // 6], q[z // 6]
        s *= [1, j, i, i * j]
        w[2 * h :] *= i
        b[2 * h :] *= j
        e = s[np.flatnonzero(s)[0]]
        F.append((s * e, b * e, w))
    return F


def matrices(F):
    """One grouped long matrix at the first occupied short bit of each label."""
    out = {}
    for s, slots in groups(F).items():
        t = (s & -s).bit_length() - 1
        out[s] = sum(F[k][0][t] * np.outer(F[k][2], F[k][1]) for k in slots)
    return out


def extract(G, h):
    from sympy import Matrix

    def inverse(X):
        N = Matrix(X)
        assert abs(N.det()) == 1
        T = np.array(N.inv(), dtype=int)
        assert np.array_equal(T @ X, np.eye(h))
        return T

    H = [(1 - v // 2, G[15 ^ (1 << v)]) for v in range(4) if 15 ^ (1 << v) in G]

    def K(i):
        return frame(h, i)

    A = sum(M[K(a), K(0)] for a, M in H)
    B = sum(M[frame(h, a, True), K(0)] for a, M in H)
    X = A @ inverse(B)
    Y = inverse(X)
    T = sum(M for a, M in H)
    D = Y @ T[K(0), K(0)] @ X
    P = D @ inverse(Y @ T[K(1), K(0)] @ X)
    Q = inverse(Y @ T[K(0), K(1)] @ X) @ D
    return X, Y, P, Q


def grouped(corners, X, Y, P, Q):
    """Regenerate every occupied short bit by the formula in the note."""
    h = len(corners)
    I = np.eye(h, dtype=int)
    E = canonical(corners)
    H = {}
    for s, slots in groups(E).items():
        for t in range(4):
            i, c = divmod(t, 2)
            M = sum(E[k][0][t] * np.outer(E[k][2], E[k][1]) for k in slots)
            if not M.any():
                continue
            for u, a, v, b in product(range(2), repeat=4):
                r, z = frame(h, u, a), frame(h, v, b)
                M[r, z] = (
                    (I if a else X)
                    @ (I if u == i else P)
                    @ M[r, z]
                    @ (I if v == c else Q)
                    @ (I if b else Y)
                )
            H[s, t] = M
    return H


def change(n, moves):
    X = np.eye(n, dtype=int)
    Y = X.copy()
    for i, j, z in moves:
        X[i] += z * X[j]
        Y[:, j] -= z * Y[:, i]
    assert np.array_equal(X @ Y, np.eye(n))
    return X, Y


def demo(corners, axes, types, p, q):
    h = len(corners)
    X, Y = change(h, axes)
    Z, V = change(h, types)
    assert all(corners[i] == corners[j] for i, j, z in types)
    P = Z @ np.diag(p) @ V
    Q = Z @ np.diag(q) @ V
    F = act(signed(corners, p, q), X @ Z, V @ Y, Z, V)
    check(corners, F)
    G = matrices(F)
    assert all(
        np.array_equal(a, b) for a, b in zip(extract(G, h), (X, Y, P, Q), strict=True)
    )
    M = grouped(corners, X, Y, P, Q)
    for s, slots in groups(F).items():
        for t in range(4):
            B = sum(F[k][0][t] * np.outer(F[k][2], F[k][1]) for k in slots)
            assert np.array_equal(M.get((s, t), np.zeros_like(B)), B)
    return {
        "corners": list(corners),
        "X": X.tolist(),
        "P": P.tolist(),
        "Q": Q.tolist(),
        "product": [[x.tolist() for x in t] for t in F],
    }


def run(times, inputs):
    # The first example has the ordinary binary grouped matrices, but a
    # non-coordinate integral splitting. Test all four corners together as well.
    samples = [
        demo([0, 0], [], [(0, 1, 1)], [1, -1], [-1, 1]),
        demo(
            [0, 1, 1, 2, 2, 2, 3],
            [(5, 1, 3), (1, 4, 1), (3, 2, -1), (2, 6, 1)],
            [(1, 2, -2), (5, 4, 1), (4, 3, -3), (3, 5, 2)],
            [-1, 1, -1, 1, -1, 1, 1],
            [1, 1, -1, 1, 1, -1, -1],
        ),
    ]
    table = []
    for h in range(1, 9):
        for d in product(range(h + 1), repeat=4):
            if sum(d) == h and list(d) == sorted(d, reverse=True):
                table.append([list(d), *[number(d, a) for a in range(1, 6)]])
    return {"counts": table, "demos": samples}
