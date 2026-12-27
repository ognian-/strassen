"""Independent spectral and window tests for the periodic LV bound."""

import json
import math
import unittest
from fractions import Fraction
from itertools import product

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import matched
from composition.lv_pilot import periodic


class Matched(unittest.TestCase):
    def test_substitution(self):
        for m in (1, 3, 5):
            for z in [Fraction(7, 8), Fraction(9, 10), Fraction(1)]:
                A = matched.blowup((2,), m)
                B = matched.blowup((4,), m)
                q = z + 1 / z
                x2 = q**2 + q + 2
                T = [2, x2 - 2]
                for i in range(2, m + 1):
                    T.append((x2 - 2) * T[-1] - T[-2])
                self.assertEqual(matched.mat(A + B, z)[0] / z ** (2 * m), T[m])
                self.assertEqual(
                    (matched.mat(A, z)[0] / z**m) ** 2 * x2, (q + 1) ** 2 * (T[m] + 2)
                )
                w = periodic.rings(A + B)
                tr = sum(a * z**i for i, a in enumerate(periodic.pressure(w)))
                self.assertEqual(tr, matched.mat(A + B, z)[0])

    def test_short_laps(self):
        # Exhaust the no-geometry endpoint rights independently.
        for n in (3, 4, 5, 6):
            for w in product((2, 4), repeat=n):
                W = periodic.rings(w)
                valid = 0
                for signs in product((-1, 1), repeat=len(W)):
                    H = [x + y for x, y in zip(W, signs)]
                    valid += all(abs(x - y) <= 1 for x, y in zip(H, H[1:] + H[:1]))
                self.assertEqual(valid, matched.mat(w, 1)[0])
                r = (valid + math.sqrt(valid**2 - 4)) / 2
                self.assertGreaterEqual(r + 1e-8, (1 + math.sqrt(2)) ** n)
                self.assertLessEqual(r - 1e-8, ((3 + math.sqrt(5)) / 2) ** n)

    def test_old_root(self):
        data = json.loads((ARCHIVE / "matched.json").read_text())
        for row in data["results"][:2]:
            n = row["m"]
            I, J = [
                periodic.root(
                    periodic.pressure(periodic.rings(matched.blowup(w, n))),
                    row["subdivisions"],
                )
                for w in (matched.LOW, matched.HIGH)
            ]
            self.assertEqual(
                [str(I[0] / J[1]), str(I[1] / J[0])], row["binary_log_arguments"]
            )
            self.assertGreater(I[0], J[1])
