"""Independent first-pair, determinant and gap tests."""

import json
import unittest
from itertools import combinations
from pathlib import Path

import numpy as np
from sympy import Matrix

from composition.fiftysix import lagjoint as h


class LagTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/lagjoint.json").read_text())

    def test_bins(self):
        for m in (6, 7):
            masks, A, labels = h.readings(m)
            z = self.data[str(2 * m)]["pair12"]
            rows = {tuple(x): np.zeros(A.shape[1], dtype=np.int64) for x in z["bins"]}
            for mask, v, labs in zip(masks, A, labels, strict=True):
                bits = [i for i in range(2 * m) if mask >> i & 1]
                earliest = {}
                for a, b in combinations(bits, 2):
                    earliest.setdefault(b - a, b)
                levels = [3 + earliest.get(j, 2 * m) for j in range(1, 2 * m)]
                self.assertEqual(levels, labs.tolist())
                key = tuple(min(x, z["n"]) for x in levels[:2])
                if key in rows:
                    rows[key] += v
            R = Matrix(np.stack(list(rows.values())))
            self.assertEqual(abs(R.det()), 1)
            self.assertEqual(R.inv(), Matrix(z["inverse"]))

    def test_prefix_rank(self):
        for m in (6, 7):
            masks, A, *_ = h.board(m)
            for k, (r, smith) in enumerate(self.data[str(2 * m)]["windows"]):
                # Full rows for all contained subsets with enough consecutive zeros.
                choices = {tuple(A[x]) for x in masks if x < 1 << k}
                self.assertEqual(Matrix(list(choices)).rank(), r)
                self.assertFalse(smith)

    def test_missing_odd_residues(self):
        _, A, L = h.readings(7)
        _, Y = h.pair(A, L, 2, 8, 15)
        self.assertEqual(h.record(Y), [22, [21]])
        # Gaussian elimination directly in the residue fields.
        for p, want in [(2, 22), (3, 21), (5, 22), (7, 21)]:
            x = Y.copy() % p
            r = 0
            for col in x.T:
                piv = np.flatnonzero(col[r:])
                if len(piv):
                    t = r + piv[0]
                    x[[r, t]] = x[[t, r]]
                    x[r] *= pow(int(col[r]), -1, p)
                    scale = col.copy()
                    scale[r] = 0
                    x[:] = (x - scale[:, None] * x[r]) % p
                    r += 1
            self.assertEqual(r, want)
