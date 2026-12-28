"""Small exact controls for the native exchange and volume certificates."""

import json
import unittest
from itertools import combinations
from math import comb, prod
from pathlib import Path

import numpy as np
from sympy import Matrix

from composition.fiftyfour import _addresses as ad
from composition.fiftysix import _twominor as tp
from composition.fiftysix import binpairs as bp


class BinPairs(unittest.TestCase):
    def test_explicit_determinants(self):
        # A nonunit odd determinant and two swaps crossing the SIMD boundary.
        for n in (6, 131):
            a = np.eye(n, dtype=np.int64)
            a[:3, :3] = np.array([[2, -1, 2], [5, 4, 0], [1, 1, 1]])
            a[0, n - 1] = 17
            V = np.eye(n, dtype=np.int64)[[2, 0, 1, n - 1]].copy()
            V[2, 3] = 2**16
            V[1, -1] = 2**39
            if n == 6:
                V = np.vstack(
                    [V, np.array([[1, -5, 9, 2, 1, -1], [0, 2, 4, 8, -11, 0]])]
                )
            A = Matrix(a.tolist())
            d = abs(int(A.det()))
            self.assertEqual(d % 2, 1)
            rows = tp.residues(a, V, d)
            Y = Matrix(V.tolist()) * A.inv() * d
            self.assertEqual(
                rows.tolist(), [[int(x) & tp.MASK for x in r] for r in Y.tolist()]
            )
            r = tp.classify(rows, d)
            cands = []
            count = 0
            pairs = list(combinations(range(n), 2))
            y = Y.tolist()
            for i, j in combinations(range(len(V)), 2):
                for h, k in pairs:
                    det = int((y[i][h] * y[j][k] - y[i][k] * y[j][h]) / d)
                    if n == 6:
                        B = a.copy()
                        B[[h, k]] = V[[i, j]]
                        self.assertEqual(abs(det), abs(Matrix(B.tolist()).det()))
                    count += int(det % 65536 in (1, 65535))
                    if det & tp.MASK in (1, tp.MASK):
                        cands.append([i, j, h, k])
            self.assertEqual(sorted(r["pass60"]), sorted(cands))
            self.assertEqual(r["pass16"], count)
            self.assertGreater(len(cands), 0)

    def test_prices(self):
        a = json.loads(
            (Path(__file__).parent / "artifacts/campaign56/binpairs.json").read_text()
        )
        for p, answer, frob in ((6, 1, 11599), (7, 411, 32045), (8, 30, 438210)):
            z = a[str(p)]["physical"]
            n, d = z["all_pairs"]["size"]
            self.assertEqual(z["all_pairs"]["exchanges"], comb(n, 2) * comb(d, 2))
            self.assertFalse(z["all_pairs"]["pass60"])
            sizes = z["sum_sizes"]
            k = n - len(sizes)
            D = z["determinant"]
            self.assertLess(
                prod(sizes) * (k + n * d * (answer - 1) ** 2) ** k, D**2 * k**k
            )
            self.assertEqual(z["minimum_price"]["maximum_entry"], answer)
            _, H, masks = ad.panel(p)
            starts = bp.dl.representatives(p)
            W = np.vstack(
                [
                    u
                    for _, u in list(bp.old.measured(p, starts, H, masks, False))[
                        : 2 + (p == 8)
                    ]
                ]
            )
            total = int(np.sort((W * W).sum(axis=1))[-n:].sum())
            self.assertEqual(total, frob)
            if p == 7:
                self.assertLess(
                    prod(sizes) * (k + d * 6 * 180) ** (2 * k), D**2 * k ** (2 * k)
                )

    def test_class_bound(self):
        d = 3
        U = np.array([[1, 2, 0], [0, 1, 3], [0, 0, 1]])
        W = np.vstack([U, [[2, 3, 7], [3, 4, 1]]])
        W = np.vstack([W, -W[[0, 1]].sum(axis=0), -W[[2, 3, 4]].sum(axis=0)])
        h = max(abs(int(Matrix(W[list(p)]).det())) for p in combinations(range(7), d))
        rec = bp.required(3, 4, [3, 4], h)
        worst = W[3:] @ np.array(Matrix(U).inv(), dtype=np.int64)
        self.assertLessEqual(rec["norm_squared"], np.max((worst**2).sum(axis=1)))
