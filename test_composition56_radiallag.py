import json
import unittest
from math import gcd
from pathlib import Path

import numpy as np
from sympy import Matrix

from composition.fiftysix._oriented import board
from composition.fiftysix.radiallag import Q, bounds
from test_composition56_physicalodd import label


class TestMixed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(Path("artifacts/campaign56/radiallag.json").read_text())

    def test_integer_inverses(self):
        for d in self.data.values():
            rows = {j: r for j, a, b, r in d["rows"]}
            X = Matrix([rows[j] for j in d["inverse_list"]])
            self.assertEqual(Matrix(d["inverse"]) * X, Matrix.eye(X.cols))
            for j in range(33, 151):
                a, b = bounds(j)
                self.assertEqual(gcd(a * b, Q), 1)
                self.assertLess(a * 60, j * Q)
                self.assertLess(j * Q, b * 60)
                self.assertTrue(
                    all(x % 3 == 0 or x * 60 == j * Q for x in range(a + 1, b))
                )

    def test_twelve_index(self):
        d = self.data["12"]
        rows = {j: r for j, a, b, r in d["rows"]}
        for key, z in (("1/3", 5), ("2/4", 1)):
            self.assertEqual(abs(Matrix([rows[108], d["mixed"][key][2]]).det()), z)

    def test_congruences_on_labels(self):
        d = self.data["14"]
        m, C, _, reps, _ = board(7)
        e = d["mod21"]
        g = C @ np.array(e["u"])
        self.assertEqual(2 * e["side"], abs(g[reps]).sum())
        h = np.zeros(1 << 14, dtype=int)
        seen = set()
        for x, bank in e["labels"]:
            for r, j, w in bank:
                self.assertNotIn((r, j), seen)
                seen.add((r, j))
                self.assertEqual(label(r, j, 7, 1, "shortcut8"), w)
                for _ in range(14):
                    h[w] += int(np.sign(g[x]))
                    w = (w >> 1) + ((w & 1) << 13)
        np.testing.assert_array_equal(g, h)

        def lag(w, s, n):
            x = w & (w << s)
            return min(n, (int(x) & -int(x)).bit_length() + 2) if x else n

        y = np.zeros((16, 16), dtype=int)
        z = 0
        for w in m:
            y[lag(w, 2, 15), lag(w, 8, 15)] += g[w]
            if (lag(w, 1, 11), lag(w, 2, 11)) == (4, 10):
                z += g[w]
        self.assertTrue(np.all(y % 21 == 0))
        self.assertEqual(z, 10)
