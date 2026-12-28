"""Checks on the actual ten-bit rows and the six-spare service witness."""

import json
from itertools import combinations, product
from pathlib import Path
from unittest import TestCase

import numpy as np
from sympy import Matrix

from composition.fiftysix.wirepivot import menu

R = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/wirepivot.json").read_text()
)


class TestPivot(TestCase):
    def test_one_move(self):
        B, V = menu()
        self.assertEqual(abs(Matrix(B).det()), 6)
        H = np.array(6 * Matrix(B).inv(), int)
        D = V @ H
        self.assertEqual(
            list(map(list, np.argwhere(abs(D) == 1))),
            [x["exchange"] for x in R["pivots"]],
        )
        for r in R["pivots"]:
            i, j = r["exchange"]
            C, W = B.copy(), V.copy()
            C[j], W[i] = V[i], B[j]
            A = np.array(Matrix(C).inv(), int)
            F = W @ A
            for pos, j in enumerate((7, 8)):
                self.assertEqual(np.flatnonzero(F[:, j]).tolist(), [36 + pos])
            # At six or fewer spares, test the fixed two plus every set of four
            # others. Removing one of them must always cause a rank failure.
            good = sorted(set(np.flatnonzero(F.any(1))) - {36, 37})
            trials = np.array([[36, 37, *x] for x in combinations(good, 4)])
            feasible = np.ones(len(trials), bool)
            for p in (2, 3, 5, 7, 11, 13, 17):
                feasible &= (F[trials] % p != 0).any(1).all(1)
            self.assertLessEqual(abs(F).max(), 15)
            self.assertEqual(int(feasible.sum()), r["sets"])
            U = F[trials[feasible]]
            for j in range(2, 6):
                self.assertFalse(
                    (np.gcd.reduce(np.delete(U, j, axis=1), axis=1) == 1).all(1).any()
                )
            G = abs(U)
            singles = (G == 1).any(1).all(1)
            self.assertEqual(int(singles.sum()), r["single"])
            P = np.where(G == 1, G.max(2, keepdims=True), 1000).min(1).max(1)
            self.assertEqual(P.min(), r["row"])

    def test_frame(self):
        B, V = menu()
        r = R["reassigned"]
        B[2] = V[9]
        W = np.vstack([B, V[r["frame"]]])
        p, cost, m, ival, step, P, S, rules = r["best"]
        self.assertEqual([p, cost, m, ival, step], [1, 6, 2, 6, 2])
        self.assertEqual(sorted(P + S), list(range(22)))
        for j, (_, i) in enumerate(rules):
            Q = P.copy()
            Q[j] = S[i]
            M = Matrix(W[Q])
            self.assertEqual(abs(M.det()), 1)
            A = np.array(M.inv(), int)
            self.assertLessEqual(abs(A).max(), 6)
            self.assertLessEqual(abs(W[P[j]] @ A).max(), 1)
            self.assertTrue(np.array_equal(A @ (49 * W[Q]), 49 * np.eye(16, dtype=int)))
        T = np.array(r["worst_free_inverse"])
        self.assertTrue(np.array_equal(T @ W, np.eye(16)))
        self.assertFalse(T[:, 0].any())
        v = np.array(Matrix(B).inv(), int)
        h = v[:, 15] - v[:, 0]
        self.assertEqual(abs(h[5]), 6)
        self.assertEqual(np.flatnonzero(W @ h).tolist(), [0, 15])
        self.assertEqual(abs(W[15] @ h), 1)

    def test_incompatibility(self):
        B, V = menu()
        r = R["pivots"][3]
        i, j = r["exchange"]
        B[j] = V[i]
        U = V[r["frame"]] @ np.array(Matrix(B).inv(), int)
        choices = np.array(list(product((-1, 0, 1), repeat=6)))
        coeff = choices @ U
        ok = abs(coeff).max(1) <= 1
        unavailable = np.flatnonzero(~np.hstack([coeff, choices])[ok].any(0)).tolist()
        self.assertEqual(unavailable, [0, 5, 6, 15, 16, 21])
        self.assertEqual(unavailable, r["unit"]["over"])
        self.assertTrue(np.array_equal(U[3:5], np.eye(16)[7:9]))
