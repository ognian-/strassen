"""Independent local and scheduling controls for the rational sextics."""

import json
from itertools import combinations, product
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftynine import nodecurves as curve


class TestCurves(TestCase):
    def test_equations(self):
        for n, t, a, b in [
            (3, 0, 45, 29),
            (3, 1, 251, 177),
            (5, 0, 155, 77),
            (5, 1, 773, 541),
        ]:
            self.assertEqual(
                curve.coefficients(n, t),
                (-8 * a, -32 * b, -20 * a, 0, 10 * a, 8 * b, a),
            )

    def test_counts(self):
        data = json.loads((ARCHIVE / "nodecurves.json").read_text())
        for n in (3, 5):
            f, g = (curve.coefficients(n, t) for t in (0, 1))
            table = data[str(n)]
            self.assertEqual(len(table["local"]), 29)
            for p, l, r in table["local"]:
                if p >= 7:
                    for form, row in [(f, l), (g, r)]:
                        self.assertEqual(
                            curve.direct(form, p), (*row[:2], tuple(row[2]))
                        )
                self.assertEqual((l[1] - r[1]) % p, 0)
                self.assertEqual(abs(l[1] - r[1]), 4 * p * int(p in table["marked"]))
        self.assertIn(3, data["3"]["marked"])
        self.assertNotIn(11, data["3"]["marked"])
        self.assertIn(11, data["5"]["marked"])
        self.assertIn(19, set(data["3"]["marked"]) & set(data["5"]["marked"]))

    def test_prime_nineteen(self):
        left, right = (curve.direct(curve.coefficients(3, t), 19) for t in (0, 1))
        self.assertEqual(
            (left, right), ((-4, 42, (2, 2, 2)), (0, -34, (1, 1, 1, 1, 2)))
        )
        self.assertEqual(
            [next(curve.powers(row, 19)) for row in [left, right]], [118, 118]
        )

    def test_fixed_queries(self):
        for r in range(1, 5):
            all_inputs = list(product((0, 1), repeat=r))
            for k in range(r + 1):
                best = len(all_inputs)
                for forms in combinations(range(1, 1 << r), k):

                    def label(bits, rows=forms):
                        return tuple(
                            sum(b * ((a >> i) & 1) for i, b in enumerate(bits)) % 2
                            for a in rows
                        )

                    required = {label(x) for x in all_inputs if not all(x)}
                    best = min(best, sum(label(x) in required for x in all_inputs))
                self.assertEqual(best, 2**r - int(r == k))
