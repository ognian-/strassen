"""LX. Nine rational products for three simultaneous public quarter turns."""

import itertools
from math import lcm

import numpy as np
from sympy import Matrix, diag, eye

from .lieorders import emit
from .lieproducts import PAIRS, P, canonical, pack

CHI = Matrix([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]])


def normalize(matrices, h, alpha):
    # Domain P has columns constant, p1,p2,p3. All outputs have sum zero.
    P = Matrix.ones(4, 1).row_join(CHI)
    hh = diag(*h)
    F = []
    for M in matrices:
        w = hh * M * hh
        w = w + diag(*list(w * Matrix.ones(4, 1)))
        assert Matrix.ones(1, 4) * w == Matrix.zeros(1, 4)
        F.append(w)
    V = Matrix.hstack(*[F[i] * P[:, i + 1] for i in range(3)])
    V = V * diag(*alpha).inv()
    G = (V.T * V).inv() * V.T
    D = []
    for i in range(4):
        W = Matrix.hstack(*[G * M * P[:, i] for M in F])
        assert V * W == Matrix.hstack(*[M * P[:, i] for M in F])
        D.append(W)
        if i:
            assert W == alpha[i - 1] * eye(3)[:, i - 1] * eye(3)[i - 1, :]
    return hh.inv() * V, P.inv() * hh.inv(), D


def whole(A, B, t):
    W = t * A + B
    # Rank one completion. Solve the six off-diagonal entries by ratios.
    v = Matrix([1, W[1, 2] / W[0, 2], W[2, 1] / W[0, 1]])
    c = Matrix([[W[1, 0] / v[1], W[0, 1], W[0, 2]]])
    assert all((v * c)[i, j] == W[i, j] for i, j in itertools.permutations(range(3), 2))
    return v.col_join(v / t), c


def primitive(X):
    columns = []
    denominators = []
    for j in range(X.cols):
        d = lcm(*(int(w.q) for w in X[:, j]))
        columns.append(X[:, j] * d)
        denominators.append(d)
    return Matrix.hstack(*columns), diag(*denominators)


def list9():
    J = Matrix.zeros(4, 4)
    K = Matrix.zeros(4, 4)
    J[0, 1] = J[2, 3] = K[0, 2] = 1
    K[1, 3] = -1
    J = J - J.T
    K = K - K.T
    M = [J, K, -J * K]
    V, U, D = normalize(M, [1] * 4, [1] * 3)
    W, H, E = normalize(M, [1, 3, 3, 3], [7 * 3, 7 * 4, 7 * 8])
    A, B = D[0], E[0]
    scale = 3 / B[0, 1]
    W = W / scale
    E = [scale * X for X in E]
    B = E[0]
    assert [A[0, 1], A[1, 2], A[2, 0]] == [1, 1, 1]
    assert [B[0, 1], B[1, 2], B[2, 0]] == [3, 4, 8]
    terms = [(eye(6)[:, i], eye(3)[i % 3, :]) for i in range(6)]
    terms.extend(whole(A, B, t) for t in (-2, -6, -7))

    def vec(M):
        return M.reshape(18, 1)

    space = Matrix.hstack(*[vec(u * c) for u, c in terms])
    targets = Matrix.hstack(
        *[vec(X.col_join(Matrix.zeros(3, 3))) for X in D],
        *[vec(Matrix.zeros(3, 3).col_join(X)) for X in E],
    )
    Z = space.gauss_jordan_solve(targets)[0]
    assert space * Z == targets
    X = diag(V, W) * Matrix.hstack(*(u for u, c in terms))
    Y = Z * diag(U, H)
    read = Matrix.hstack(*(c.T for u, c in terms))
    x, dx = primitive(X)
    y, dy = primitive(Y.T)
    C = read * dx.inv() * dy.inv()
    C, Cd = primitive(C.T)
    return (
        np.array(x.T.tolist(), dtype=int),
        np.array(y.T.tolist(), dtype=int),
        [[int(Cd[i, i]), *map(int, C[:, i])] for i in range(3)],
    )


def run():
    x, y, r = list9()
    ans = {}
    count = 0
    for a, b in itertools.permutations(PAIRS, 2):
        if set(a).isdisjoint(b):
            continue
        J, K = P[a], P[b]
        T, _, _ = canonical(J, K)
        out = pack(x @ T, y @ T, r, [J, K, -J @ K])
        if not count:
            ans = {"axes": [a, b], "terms": out}
        count += 1
        assert np.any(x[:, -4:] != 0)
    return {"terms": 9, "orientations": count, "example": ans}


if __name__ == "__main__":
    emit(run)
