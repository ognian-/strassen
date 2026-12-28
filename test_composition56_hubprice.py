"""Recompute rank prices using explicit annihilators and whole lifted matrices."""

import unittest

import numpy as np

from composition.fiftysix import hubprice as t


def diagonal(A, B):
    return np.block(
        [
            [A, np.zeros((len(A), B.shape[1]), dtype=int)],
            [np.zeros((len(B), A.shape[1]), dtype=int), B],
        ]
    )


def null(A):
    return t.tradeoff.kernel(A)


def lift(index, s, v, profile):
    rev, g = list(t.tradeoff.orientations())[index // 9]
    L, P, Q = t.TESTS[index % 9]
    H = L[list(g)] % 2
    if rev:
        H, P, Q = H.transpose((0, 2, 1)), Q.T, P.T
    z = np.zeros_like(H[0])
    E = np.block([[H[0], H[1]], [H[2], H[3]]])
    A = np.block(
        [
            [H[2] ^ (v & 1) * H[3], ((v >> 1) & 1) * H[3], (v >> 2) * H[3]],
            [H[s], H[0], H[1]],
            [z, H[2], H[3]],
        ]
    )
    p = np.kron(np.eye(3, dtype=int), P)
    q = np.kron(np.eye(3, dtype=int), Q)
    N = len(H[0])
    local = t.tradeoff.cost(A, p, q)
    base = 0
    for bit in range(7):
        if not profile >> bit & 1:
            continue
        if bit < 4:
            c, d, r, w, M = t.center(H, P, Q, bit)
            C = r @ M @ w
            p0 = null(null(P) @ r.T)
            q0 = null(null(Q.T) @ w).T
            cross = H[3] @ w
            assert np.array_equal((p0 @ r) % 2, c)
            assert np.array_equal((w @ q0) % 2, d)
        else:
            p0, q0 = np.kron(np.eye(2, dtype=int), P), np.kron(np.eye(2, dtype=int), Q)
            C = E
            cross = [
                np.hstack([H[3], z]),
                np.hstack([z, H[3]]),
                np.hstack([H[3], H[3]]),
            ][bit - 4]
        base += t.tradeoff.cost(C, p0, q0)
        A = diagonal(A, C)
        if C.shape[1]:
            A[:N, -C.shape[1] :] = cross
        p, q = diagonal(p, p0), diagonal(q, q0)
    return t.tradeoff.cost(A, p, q) - base, local


class Hubs(unittest.TestCase):
    def test_pivot(self):
        for group, coords in [
            (((0,), (((), (6,)),), ()), (0,)),
            (((0,), (((), (6,)),), (15,)), (0, 3)),
        ]:
            for i in t.TWO[1]:
                model = list(t.probes(group))[i]
                A, P, Q, a, b, _rev, f = model
                U = A[:, [b * (x ^ (f & 1)) + j for x in coords for j in range(b)]]
                V = A[[a * (x ^ (f >> 1)) + j for x in coords for j in range(a)]]
                left, right = null(U.T), null(V).T
                p = null((P @ U).T) @ P
                q = Q @ null(V @ Q).T
                rank = t.tradeoff.rank
                fee = rank(p @ A @ right) + rank(left @ A @ q) - rank(p @ A @ q)
                self.assertEqual(fee, t.descended(model, coords, coords))

    def test_local(self):
        rows = np.array(list(t.family())).reshape(7, 2, 8, 80)
        for ii, i in enumerate(t.TWO[0]):
            for j in (0, 1):
                for v0 in (0, 22, 47, 63, 79):
                    v = (ii * 5 + j * 7 + v0) % 8
                    expected, local = lift(i, 2 + j, v, t.PROFILES[v0])
                    self.assertEqual(expected, rows[ii, j, v, v0])
                    self.assertEqual(local, rows[ii, j, v, 0])

    def test_profile(self):
        self.assertEqual(len(set(t.PROFILES)), 80)
        price = sum(
            w * np.array(r)
            for w, r in zip(
                t.TWO[0].values(),
                np.array(list(t.family())).reshape(7, 2, 8, 80),
                strict=True,
            )
        )
        self.assertEqual(price.min(), 162)
