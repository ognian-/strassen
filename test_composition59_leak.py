"""Independent check of conditional placement and one-bit baselines."""

import json
from unittest import TestCase

from composition.campaign59 import ARCHIVE


class PartialScale(TestCase):
    def test_cells(self):
        D = json.loads((ARCHIVE / "leak.json").read_text())
        self.assertEqual(len(D), 108)
        self.assertEqual(
            [(m, n, p) for m, n, k, p, vals, v in D if v[0] != n and k >= 12],
            [(4, "selected", 256)],
        )
        self.assertEqual(sum(r[1] == r[-1][2] for r in D if r[2] >= 12), 72)
        self.assertEqual(sum(r[1] == r[-1][1] for r in D if r[2] >= 12), 24)
        self.assertEqual(sum(r[1] == r[-1][2] for r in D if r[2] == 8), 12)

    def test_contrasts(self):
        pair = json.loads((ARCHIVE / "doubleball.json").read_text())
        single = json.loads((ARCHIVE / "shortbands.json").read_text())["bands"]
        direct = {(m, s, k): p for m, s, k, p, *_ in single}
        joint = {(r["dimension"], r["law"], r["k"]): r["paired"] for r in pair}
        for m, s, k, r, vals, _ in json.loads((ARCHIVE / "leak.json").read_text()):
            one, two = direct[m, s, k], joint[m, s, k]
            for i, series in enumerate(
                zip(
                    *[
                        (q + (r - 1) * p * p, q + (r - 1) * p, q - p * p)
                        for q, p in zip(two, one)
                    ]
                )
            ):
                a, b, c = series
                u, v = 2.5 - m, 3.5 - m
                first = a - b * 2**-m
                second = (b - c * 2**-m) / 2**2.5
                scale = ((2**u - 1) / u) / ((2**v - 1) / v)
                fit = (first - second) / (2 * first - second) * 2**k * scale
                self.assertAlmostEqual(fit, vals[i], delta=1e-6)

    def test_dimension_four(self):
        h = 2**-12

        def z(y):
            return (3 * y**2 - 4 * y**2.5) ** 2

        residual = z(h) - z(2 * h) / 16
        correct = -24 * h**4.5 * (1 - 2**0.5) - 16 * h**5
        self.assertAlmostEqual(residual, correct, delta=h**5 * 1e-8)
