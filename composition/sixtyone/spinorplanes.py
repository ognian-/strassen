"""Trace-normal derivatives and one-label reconstruction in the Theory 315 table."""

from itertools import permutations

import numpy as np
from sympy import I, Matrix, factor, symbols

from ..sixty.choicesbase import emit
from ..sixty.lieorders import cd

E = np.eye(8, dtype=np.int64)
T = cd(8)
L = T.transpose(0, 2, 1)
R = T.transpose(1, 2, 0)


def transformed(F):
    assert np.array_equal(F.T @ F, E)
    return np.einsum("ia,jb,kc,abc->ijk", F, F, F, T)


def label(t, i, j):
    """The actual labelled columns of both families at a+i*b."""
    v = Matrix(t[i].T.tolist()) + I * Matrix(t[j].T.tolist())
    w = Matrix(t[:, i].T.tolist()) + I * Matrix(t[:, j].T.tolist())
    return v, w


def chart():
    z = symbols("z")
    c = [z, 1 - z * z / 4, I * (1 + z * z / 4)]
    v, w = [
        sum(
            (x * Matrix(a.tolist()) for x, a in zip(c, s[:3], strict=True)),
            Matrix.zeros(8),
        )
        for s in (L, R)
    ]
    cells = [0, 1, 4, 5]
    assert all(M[:, cells].subs(z, 0).rank() == 4 for M in (v, w))
    A = v[:, cells[1:]].T @ w[:, cells[1:]]
    d = factor(A.det())
    assert not (d - 8 * z**2 * (1 + z**2 / 4) ** 4).expand()
    assert A.subs(z, 0).rank() == 1
    assert A.diff(z).subs(z, 0)[1:, 1:].det() == 4
    return {
        "columns": cells,
        "pairing": [[str(factor(x)) for x in A.row(i)] for i in range(3)],
        "det": str(d),
        "contact_two": str(factor(d.subs(z, z**2))),
    }


def readings(t, a, b):
    # The induced complex structure J is computed here from the full old
    # table. Its graph and the -1-i*w vector are then verified to span the
    # actual marked plane. Recover the multiplication using only w,J,omega.
    w = t[a, b]
    h = int(np.flatnonzero(w)[0])
    C = np.delete(E, [0, a, b, h], axis=0).T
    A, B = t[a].T, t[b].T
    J = A @ B
    D = C.T @ J @ C
    assert np.array_equal(C @ D, J @ C)
    assert np.array_equal(D @ D, -np.eye(4, dtype=int))
    # For p in C, x=p+i Jp is c(-a p), and y=(a p)c.
    P = -A @ C
    Q = A @ C
    assert np.array_equal(A @ P, C) and np.array_equal(B @ P, J @ C)
    assert np.array_equal(t[:, a].T @ Q, C) and np.array_equal(t[:, b].T @ Q, J @ C)
    assert np.array_equal(A[:, a], -E[0]) and np.array_equal(B[:, a], -w)
    assert np.array_equal(t[a, a], -E[0]) and np.array_equal(t[a, b], w)
    # Derivative in the unit direction of the bilinear pairing.
    X, Y = C, J @ C
    omega = [P.T @ Z + Z.T @ Q for Z in (X, Y)]
    assert all(np.array_equal(z, -z.T) for z in omega)
    pair = lambda x, y: np.einsum("ia,jb,ijk->abk", x, y, t)
    assert np.array_equal(
        pair(X, X) - pair(Y, Y),
        -omega[0][:, :, None] * E[a] + omega[1][:, :, None] * E[b],
    )
    assert np.array_equal(
        pair(X, Y) + pair(Y, X),
        -omega[1][:, :, None] * E[a] - omega[0][:, :, None] * E[b],
    )
    pure = rebuild(a, b, w, C, D, omega)
    assert np.array_equal(pure, t)
    return [a, b, w.tolist(), D.tolist(), [x.tolist() for x in omega]]


def rebuild(a, b, w, C, D, omega):
    """Multiplication determined by one graph and one transverse form."""
    U = np.column_stack([E[0], E[a], E[b], w, C])
    assert np.array_equal(U.T @ U, E)
    M = np.zeros_like(T)
    M[:4, :4, :4] = cd(4)
    for i, Q in enumerate([-omega[0] // 2, omega[1] // 2, D], 1):
        # Q[p,q] = <e_i * p,q>. On C, left w is -J.
        M[i, 4:, 4:] = Q
        M[4:, i, 4:] = -Q
        M[4:, 4:, i] = Q
    M[0] = M[:, 0] = E
    M[:, :, 0] = 2 * np.outer(E[0], E[0]) - E
    return np.einsum("ia,jb,kc,abc->ijk", U, U, U, M)


def off_divisor():
    v, w = label(T, 0, 1)
    f = Matrix.hstack(*(Matrix(E[2 * i]) + I * Matrix(E[2 * i + 1]) for i in range(4)))
    common = lambda x, y: x.rank() + y.rank() - x.row_join(y).rank()
    assert [common(v, w), common(v, f), common(w, f)] == [1, 3, 2]
    # The two complementary spectral images recover the whole operator.
    kernels = []
    for i in range(1, 8):
        v, _ = label(T, 0, i)
        U = Matrix.hstack(*v.columnspace(), *v.conjugate().columnspace())
        J = U * Matrix.diag(*([-I] * 4 + [I] * 4)) * U.inv()
        assert J == Matrix(L[i].tolist())
        kernels.append(str(U.det()))
    return kernels


def forecasts():
    # Basic involutions. The first is a genuine automorphism. The second
    # is orientation preserving and preserves the one trace-zero flag.
    auto = np.diag([(-1) ** (x & 1) for x in range(8)])
    assert np.array_equal(transformed(auto), T)
    twist = E.copy()
    twist[4:, 4:] = L[3, 4:, 4:]
    flip = E.copy()
    flip[3, 3] = -1
    opp = 2 * np.outer(E[0], E[0]) - E
    turn = transformed(twist)
    assert not np.array_equal(turn, T)
    assert np.array_equal(transformed(opp), T.swapaxes(0, 1))
    v, w = label(T, 1, 2)
    assert v.row_join(w).rank() == 5
    vv, ww = label(turn, 1, 2)
    assert v.row_join(vv).rank() == w.row_join(ww).rank() == 4
    p, q = readings(T, 1, 2), readings(turn, 1, 2)
    assert p[:4] == q[:4] and np.array_equal(p[4], -np.array(q[4]))
    changed = []
    for i in (0, 1):
        a, b = (1, 2) if i else (0, 1)
        V, W = label(T, a, b)
        changed.append([])
        for F in (twist, flip, opp, auto):
            A, B = label(transformed(F), a, b)
            changed[-1].append([8 - V.row_join(A).rank(), 8 - W.row_join(B).rank()])
    # A one-point failure away from the trace divisor, preserving L_1.
    rival = E.copy()
    rival[2:4, 2:4] = -np.eye(2, dtype=int)
    twin = transformed(rival)
    assert np.array_equal(twin[1], T[1]) and not np.array_equal(twin[2], T[2])
    return {
        "intersections": changed,
        "twist": twist.tolist(),
        "normal": [p, q],
        "other_label": [T[2, 4].tolist(), twin[2, 4].tolist()],
    }


def run():
    return {
        "transverse": chart(),
        "pairs": [readings(T, a, b) for a, b in permutations(range(1, 8), 2)],
        "spectral": off_divisor(),
        "frames": forecasts(),
    }


if __name__ == "__main__":
    emit(run)
