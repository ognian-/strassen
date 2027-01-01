"""Independent presentation and modular checks on the minimal lifted equation."""

import itertools
import json
import unittest
from pathlib import Path

import numpy as np
from sympy import Matrix

from composition.sixtyone.single import P, chambers, deficit, evaluation, profiles


class Single(unittest.TestCase):
    def test_inverse(self):
        W = Matrix(
            6,
            6,
            lambda i, j: (
                3 * int(i == j)
                if max(i, j) == 5
                else 2 * int(i == j) + int(j == (i + 1) % 5)
            ),
        )
        B = 33 * W.inv()
        self.assertEqual(W.det(), 99)
        for n in range(1, 5):
            for m, pr in profiles(n).items():
                row = Matrix(1, 6, m) * B
                self.assertEqual(tuple(-row[j] for j in range(5)), pr)
                self.assertEqual(row[5], 11 * m[5])

    def test_offsets(self):
        cols = profiles(1)
        eligible = chambers(1, cols)
        actual = {
            tuple(map(max, zip(*a, strict=True)))
            for k in range(1, 7)
            for a in itertools.combinations(cols.values(), k)
        }
        self.assertEqual(set(eligible), actual)
        t = (1, 16, -8, 4, -2)
        self.assertIn(t, chambers(2, profiles(2)))
        W = Matrix(5, 5, lambda i, j: 2 * int(i == j) + int(j == (i + 1) % 5))
        self.assertEqual(list(Matrix([t]) * W), [0, 33, 0, 0, 0])
        assert all(2 * t[j] + t[j - 1] >= 0 for j in range(5))
        self.assertLess(2 * t[2] + t[3], 0)
        m = tuple(map(max, zip(*cols.values(), strict=True)))
        self.assertEqual(sum(m) + 11, 51)
        self.assertIn(
            1, {abs(x[0] - y[0]) for x, y in itertools.combinations(cols.values(), 2)}
        )

    def test_restriction(self):
        for sign in (-1, 1):
            M = evaluation(profiles(1), sign)
            for i in range(6):
                z = np.delete(M, i, axis=0)
                self.assertEqual(deficit(z), 0)
            self.assertEqual(deficit(M), 1)
            M[0] = 0
            M[1] = 0
            self.assertGreaterEqual(deficit(M), 2)
            self.assertEqual(P, 331)

    def test_retained(self):
        p = Path(__file__).parent / "artifacts/campaign61/single.json"
        out = json.loads(p.read_bytes())
        self.assertEqual([o["candidates"] for o in out.values()], [46, 1286, 3701, 550])
        self.assertEqual(
            [b[:3] for o in out.values() for b in o["loss"]], [[51, [8] * 5, [1, 1]]]
        )
