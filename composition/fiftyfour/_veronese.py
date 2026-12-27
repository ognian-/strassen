"""Coordinates for 7a products on 2a blocks. X, Y and block bases are distinct."""

from itertools import product

import numpy as np
from sympy import Matrix, diag, eye, kronecker_product, zeros
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftythree.rigidboxes import evaluation, target

J = Matrix([[0, -1], [1, 0]])
AXES = ((1, 0), (0, 1), (1, 1), (1, -1))


def integer(A):
    if any(not x.is_Integer for x in A):
        raise ValueError("nonintegral factor")
    return np.array(A, dtype=int)


def squares(D):
    # Coordinates on traceless matrices in order 01,10,00.
    return Matrix.hstack(
        *(
            kronecker_product(Matrix([r * r, -s * s, -r * s]), A)
            for (r, s), A in D.items()
        )
    )


def index(V, h, key):
    off = 0
    for x, A in V.items():
        if x == key:
            return [3 * h * d + off + j for d in range(2) for j in range(A.cols)]
        off += A.cols
    raise KeyError(key)


def sections(R, A, C):
    """The inverse is built from scalar restrictions on the two short lines."""
    h = len(R)
    assert sum(a.cols for a in A.values()) == sum(c.cols for c in C.values()) == 3 * h
    blocks = {}
    L = zeros(6 * h)
    for x, y in product(A, C):
        u, v = Matrix(x), Matrix(y)
        D = diag(*[((J * v).T * r * (J * u))[0] for r in R])
        H = A[x].T * D * C[y]
        block = kronecker_product(v * u.T, H)
        rows, cols = index(A, h, x), index(C, h, y)
        for i, k in enumerate(rows):
            for j, l in enumerate(cols):
                L[k, l] = block[i, j]
        blocks[x, y] = H.rank()
    return L, blocks


def factor(Z):
    # A basis of the integral column lattice. Never cast rational
    # elimination factors to integers before the reconstruction check.
    U = hermite_normal_form(Z)
    V = U.gauss_jordan_solve(Z)[0]
    assert U * V == Z
    integer(V)
    return U, V


def build(R, A, C):
    h = len(R)
    L, B = sections(R, A, C)
    if abs(L.det()) != 1 or sum(B.values()) != 6 * h:
        raise ValueError("unimodular inverse and the full rank sum required")
    G = L.inv()
    words = []
    for (x, y), size in B.items():
        S = G.extract(index(C, h, y), index(A, h, x))
        if not size:
            assert S.is_zero_matrix
            continue
        U, V = factor(S)
        assert U.cols == size
        for t in range(size):
            w = U[:, t].reshape(2, C[y].cols) * C[y].T
            n = A[x] * V[t, :].reshape(2, A[x].cols).T
            W = Matrix.hstack(*(w[:, j] * (J * Matrix(y)).T * R[j] for j in range(h)))
            N = Matrix.hstack(*(n[j, :].T * (J * Matrix(x)).T for j in range(h)))
            words.append((Matrix(x) * Matrix(y).T, N, W))
    for j, r in enumerate(R):
        W = eye(2 * h)[2 * j : 2 * j + 2, :]
        words.append((r.T, r.inv().T * W, W))
    P = [tuple(integer(v).flatten() for v in term) for term in words]
    assert len(P) == 7 * h and np.array_equal(evaluation(P), target(2 * h))
    return P, L, G, B


def raw_four():
    e0, e1, u, v = map(Matrix, AXES)
    R = [eye(2), Matrix([[0, 1], [1, 0]])]
    A = dict(zip(AXES, [eye(2), eye(2), e0, u], strict=True))
    C = dict(zip(AXES, [eye(2), eye(2), e1, v], strict=True))
    return R, A, C


def unit_inverse(A):
    return integer(Matrix(A).inv())


def change(P, X, U=None, V=None):
    """On the long factors apply W -> U W X and N -> V N X^{-T}."""
    if U is None:
        U = np.eye(2, dtype=int)
    if V is None:
        V = np.eye(2, dtype=int)
    Y = unit_inverse(X).T
    S, T = unit_inverse(U).T, unit_inverse(V)
    return [
        (
            (S @ s.reshape(2, 2) @ T).flatten(),
            (V @ n.reshape(2, -1) @ Y).flatten(),
            (U @ w.reshape(2, -1) @ X).flatten(),
        )
        for s, n, w in P
    ]


def flat_matrices(P):
    """Split the identity in the crossed flattening into its summands."""
    m = len(P[0][1]) // 2
    for s, n, w in P:
        yield np.einsum(
            "ic,dj,bl->bclidj", s.reshape(2, 2), n.reshape(2, -1), w.reshape(2, -1)
        ).reshape(4 * m, 4 * m)


def crossed(P):
    m = len(P[0][1]) // 2
    M = np.stack(list(flat_matrices(P)))
    assert np.array_equal(M.sum(axis=0), np.eye(4 * m))
    # Verify each projection and all individual zero compositions.
    for i, T in enumerate(M):
        H = T @ M
        assert np.array_equal(H[i], T)
        H[i] = 0
        assert not H.any()
    return np.trace(M, axis1=1, axis2=2).tolist()


def contraction(P):
    return np.array(
        [[w.reshape(2, -1) @ n.reshape(2, -1).T for _, n, _ in P] for _, _, w in P]
    )


def components(C, p=0):
    live = np.any(C % p if p else C, axis=(2, 3))
    live |= live.T
    reach = live | np.eye(len(C), dtype=bool)
    for i in range(len(C)):
        reach |= reach[:, [i]] & reach[[i], :]
    return [
        list(z) for z in sorted({tuple(np.flatnonzero(row).tolist()) for row in reach})
    ]


def serialize(P):
    return [[x.tolist() for x in term] for term in P]
