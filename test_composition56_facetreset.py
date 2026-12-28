"""Reconstruct bounded primal coefficients and dual support independently."""

import json
import unittest
from math import comb
from pathlib import Path

from composition.fiftysix import facetreset as p


def vec(i):
    return [comb(i, 3), comb(i, 9), comb(i, 26), comb(i, 89), int(i % 2 == 0), i % 2]


def exact(V, rows, x):
    return [sum(r[j] * t for r, t in zip(V, x, strict=True)) for j in rows]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/facetreset.json").read_text())

    def primal_dual(self, i, r, B):
        k, J, d, z = r
        rows = [j for j in range(6) if j != k]
        V = [vec(j) for j in range(1, i + 1)]
        M = [[vec(j)[a] for a in rows] for j in J]
        h = [
            (-1) ** j * p.c.geometry.det([v[:j] + v[j + 1 :] for v in M])
            for j in range(len(rows))
        ]
        U = sum(B[a] * q for a, q in zip(rows, h, strict=True))
        score = [sum(v[a] * q for a, q in zip(rows, h, strict=True)) for v in V]
        xs = [d if u * U > 0 else -d for u in score]
        for j, t in zip(J, z[:-1], strict=True):
            xs[j - 1] = t
        self.assertEqual(exact(V, rows, xs), [z[-1] * B[a] for a in rows])
        self.assertEqual(max(map(abs, xs)), d)
        self.assertEqual(abs(U) * z[-1], sum(map(abs, score)) * d)
        self.assertLess(0, abs(U))
        return z[-1] > d

    def test_six(self):
        B, fits = self.data["stress"]
        self.assertEqual(B, p.witness(208))
        self.assertEqual(
            [self.primal_dual(208, r, B) for r in fits], [True] * 6 + [False]
        )
        self.assertEqual(B[4:], [1, -2])

    def test_first(self):
        a, b = self.data["prefix"]
        self.assertEqual(p.witness(209), p.witness(210))
        self.assertTrue(self.primal_dual(210, a, p.witness(210)))
        self.assertFalse(self.primal_dual(209, b, p.witness(209)))

    def test_old(self):
        seen = sum(x[1] - x[2] for m, x, t in self.data["fronts"])
        self.assertEqual(seen, 51)
        self.assertEqual(sum(len(t) for m, x, t in self.data["fronts"]), 12)
        self.assertIn(p.SUFFIX, self.data["fronts"][3][-1])


if __name__ == "__main__":
    unittest.main()
