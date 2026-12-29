from itertools import combinations, pairwise
from unittest import TestCase

import numpy as np
from sympy import Matrix

from composition.fiftyseven.privatewire import bound, reassign, unit_support
from composition.fiftyseven.wirecycle import exact, reduced, rows
from composition.fortyseven.common import past


class Installed(TestCase):
    def test_minimum(self):
        W, U, M = reduced()
        R = past(57, "wirecycle")
        self.assertEqual(R["filtered"], [1527765, 42624, 4176])
        self.assertEqual(R["minors"], [[1, 2016], [5, 576], [7, 1584]])
        self.assertEqual(min(k for _, k, _, _ in R["records"]), 6)
        self.assertEqual(min(v for _, _, v, _ in R["records"]), 12)
        self.assertEqual(R["projected"], U)
        self.assertEqual(len(U), 39)
        for t in R["schemes"]:
            V = W[t["addresses"]]
            self.assertFalse((np.array(t["relations"]) @ V).any())
            self.assertEqual(t["worst"], 12)
            F = np.array(t["largest"])
            self.assertTrue(np.array_equal(F @ (49 * V), 49 * np.eye(16, dtype=int)))
        for mask, _, r, i in R["records"][::117]:
            P = M[rows(mask)]
            self.assertEqual(abs(Matrix(P[1:]).det()), 1)
            d, (Z, v) = exact(M, mask)
            self.assertFalse((v @ P).any())
            caps = abs(Z).max((1, 2))
            self.assertEqual((d, min(caps), max(caps)), (1, i, r))

    def test_exchange(self):
        W, _U, _M = reduced()
        trials = past(57, "wirebills")
        self.assertEqual([r["sets"] for r in trials], [0] * 6 + [160, 524, 343])
        for r in trials:
            for m, prices in r.get("direct_control", []):
                self.assertEqual(max(prices), 7)
            for price, bill, _, t in r["winners"]:
                p, q = t["primary"], t["spares"]
                G = np.array(t["relations"])
                self.assertEqual(abs(Matrix(W[p]).det()), 1)
                self.assertFalse((G @ W[p + q]).any())
                self.assertEqual(
                    max(int(abs(G[i]).max()) for i in t["suppliers"]), price
                )
                self.assertEqual(max(t["caps"] + [t["intact"]]), bill)
                for j, i in enumerate(t["suppliers"]):
                    self.assertEqual(abs(G[i, j]), 1)
                    self.assertEqual(G[i, 16 + i], -1)
        self.assertEqual(
            [v["winners"][0][:2] for v in trials[-3:]], [[2, 8], [2, 6], [2, 12]]
        )

    def test_deadlines(self):
        for v, r, n in zip(
            past(57, "nestedwire")["records"],
            [17, 17, 16],
            [1828, 716, 24],
            strict=True,
        ):
            self.assertEqual(v["all"]["reads"], r)
            p, g = v["all"]["example"]
            self.assertEqual(p.bit_count() + 4, r)
            self.assertTrue(all(x & p == p for x in g))
            self.assertEqual(v["single_change"]["paths"][-1], n)
            h = v["single_change"]["example"]
            for (a, b), (x, y) in pairwise(h):
                self.assertEqual(a & x, a)
                self.assertEqual((b ^ y).bit_count(), 2)

    def test_private(self):
        W, U, M = reduced()
        r = past(57, "privatewire")
        self.assertIn([17, None, 8], r[1]["min_moves"])
        self.assertIn([18, 2, 4], r[2]["min_moves"])
        self.assertIn([18, None, 4], r[2]["min_moves"])
        for u, t, x in r[1]["examples"]:
            V = W[x["labels"]]
            self.assertFalse(
                (np.array(x["relations"], dtype=int).reshape((-1, len(V))) @ V).any()
            )
            if u != 17:
                continue
            c = M[[U.index(j) for j in x["labels"]]]
            F = c[14:] @ np.array(Matrix(c[:14]).inv(), int)
            G = np.hstack((F, -np.eye(3, dtype=int)))
            H, K = unit_support(G)
            self.assertTrue(H.any(0).all())
            self.assertEqual(max(bound(K, 3)[0]), 15)
            self.assertEqual(reassign(G, K, list(range(17))), (0, None))
            # Every possible supplier set fails coverage or unit determinant.
            for S in combinations(range(17), 3):
                good = H[(H[:, S] != 0).sum(1) == 1]
                if all(good[:, i].any() for i in range(17) if i not in S):
                    self.assertNotEqual(abs(Matrix(G[:, S]).det()), 1)

    def test_independent(self):
        W, _U, _M = reduced()
        for r, p, n in zip(past(57, "freewire"), [3, 3, 2], [8, 86, 24], strict=True):
            self.assertEqual(r["tests"][-1][0], p)
            self.assertEqual(len(r["menus"]), n)
            x = r["sample"]
            A = np.array(x["first"])
            self.assertFalse(A[:, 0].any())
            self.assertEqual(max(x["caps"]), p)
            self.assertTrue(
                np.array_equal(A @ (49 * W[x["order"]]), 49 * np.eye(16, dtype=int))
            )
