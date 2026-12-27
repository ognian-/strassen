"""Independent identities for the degree bound and the inverse frame theorem."""

from itertools import product
from unittest import TestCase

import numpy as np
from sympy import Matrix, Rational, eye

from composition.fiftyfour._veronese import AXES, build, integer, squares, unit_inverse
from composition.fiftyfour.common import past
from composition.fiftyfour.fourteen import commutant
from composition.fiftythree.rigidboxes import evaluation, target


class TestExact(TestCase):
    def test_orders(self):
        for k, r in past(54, "pencil").items():
            f = list(map(Rational, r["coefficients"]))
            self.assertLessEqual(len(f) - 1, r["degree_bound"])
            for p in r["roots"]:
                u = Rational(p["root"])
                order = 0
                while f:
                    q = [f[0]]
                    for x in f[1:]:
                        q.append(u * q[-1] + x)
                    if q[-1] != 0:
                        break
                    order += 1
                    f = q[:-1]
                self.assertEqual(order, p["order"], k)
                self.assertGreaterEqual(order, p["loss"])
                self.assertGreaterEqual(p["loss"], p["lower"])
                if not r["gap"]:
                    self.assertEqual(order, p["lower"])
            self.assertEqual(len(f) - 1, r["remaining_degree"])
            if not r["gap"]:
                self.assertEqual(
                    sum(r["rank"] == 2 for r in r["roots"]) * 2, r["blocks"]
                )

    def test_quotient(self):
        # Build equation (3) in the redundant eight coordinates. On
        # traceless outputs (4) is a right inverse with no field division.
        E = np.eye(2, dtype=int)
        for entries in product((-1, 0, 1), repeat=4):
            a, b, c, d = entries
            if abs(a * d - b * c) != 1:
                continue
            R = np.array(entries).reshape(2, 2)
            T = unit_inverse(R)
            D = np.einsum("ab,cd,kl->clbakd", E, E, T) - np.einsum(
                "ca,kd,bl->clbakd", R, T, T
            )
            self.assertFalse(np.einsum("iibakd->bakd", D).any())
            self.assertFalse(np.einsum("clbiid->clbd", D).any())
            for q in ([0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -1]):
                for v in E:
                    p = np.array(q).reshape(2, 2)[:, :, None] * v
                    z = np.einsum("lk,clb->bkc", R, p)
                    self.assertTrue(
                        np.array_equal(np.einsum("clbakd,akd->clb", D, z), p)
                    )

    def test_arrays(self):
        S = past(54, "fourteen")
        L, G = np.array(S["inverse"]), np.array(S["coefficients"])
        self.assertTrue(np.array_equal(L @ G, np.eye(12)))
        self.assertEqual(int(Matrix(L).det()), -1)
        for k in ["normalized", "full", "edited"]:
            P = [
                tuple(map(np.array, t))
                for t in (S[k] if k == "normalized" else S[k]["factors"])
            ]
            T = target(4)
            if k == "edited":
                T[1, 4, 0] = 0
            self.assertTrue(np.array_equal(T, evaluation(P)))
            self.assertEqual(commutant(P, "binary")[1], 1 if k == "edited" else 2)
            if k != "edited":
                for i, (s, n, w) in enumerate(P):
                    M = s.reshape(2, 2).T
                    self.assertEqual(
                        (M @ w.reshape(2, 4) @ n.reshape(2, 4).T).trace(), 1 + (i >= 12)
                    )
                    for j, (a, b, c) in enumerate(P):
                        H = M @ c.reshape(2, 4) @ n.reshape(2, 4).T @ a.reshape(2, 2).T
                        self.assertTrue(np.array_equal(H, M * (i == j)))

    def test_repeated_full(self):
        # Three pairs and a nontrivial choice of bases in each row family.
        B = eye(3)
        B[0, 2] = 3
        B[1, 0] = -1
        A = {x: B**j for j, x in enumerate(AXES[:3])}
        C = {x: (B.T) ** (2 - j) for j, x in enumerate(AXES[:3])}
        self.assertEqual(abs(squares(A).det()), 1)
        # Equal signed third directions agree only modulo two. In
        # characteristic zero the partner must instead be perpendicular.
        with self.assertRaises(ValueError):
            build([eye(2)] * 3, A, C)
        C[AXES[3]] = C.pop(AXES[2])
        P, L, G, blocks = build([eye(2)] * 3, A, C)
        self.assertEqual(sum(blocks.values()), 18)
        self.assertTrue(np.array_equal(integer(L * G), np.eye(18)))
        self.assertTrue(np.array_equal(evaluation(P), target(6)))
