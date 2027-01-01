"""Independent monomial replay and tangent inequalities for the finite phase prices."""

from fractions import Fraction as Q
from unittest import TestCase

import numpy as np

from composition.sixty.polelimit_fault import TGT, chart, system
from composition.sixtyone.calibrations import old
from composition.sixtyone.displacedphase import PRICE, T, language


class Phase(TestCase):
    def test_receipts(self):
        for P in old(61, "displacedphase"):
            e = P["chart"]["sign"] / 1e6
            reports = P["reports"]
            for i, rule in enumerate(("one", "same", "two")):
                for code in (rule, "local" + rule):
                    bank = {
                        h: tuple(float(Q(v)) for v in pair)
                        for h, pair in P["designs"][code].items()
                    }
                    real = chart(e, bank)
                    for panel in reports[code]:
                        a, b, (line, d, j, _, _) = panel[i]
                        self.assertTrue(0 < b - a <= 3)
                        # Pair ordering in the receipt is 01, 02, 12, 03, 13, 23.
                        pair = ((0, 1), (0, 2), (1, 2), (0, 3), (1, 3), (2, 3))[j]
                        M, _names, coeff = system(real, {d}, set(line) - {d}, d, pair)
                        self.assertTrue(all(v is None for x, v in coeff))
                        V = np.vstack([x for x, v in coeff])
                        self.assertLess(float(np.max(abs(M.T @ V - TGT))), 1e-4)
                        cap = 1 if i == 0 else 2
                        if i == 1:
                            value = max(
                                np.max(np.sort(abs(x), axis=0)[-2:].sum(axis=0))
                                for x, _ in coeff
                            )
                        else:
                            value = np.max(np.sort(abs(V), axis=0)[-cap:].sum(axis=0))
                        self.assertAlmostEqual(value * abs(e), a / PRICE, delta=2e-6)
            self.assertLess(
                Q(P["designs"]["localtwo"]["f"][0]), 0
            ) if e > 0 else self.assertGreater(Q(P["designs"]["localtwo"]["f"][0]), 1)

    def test_tangent(self):
        for P in old(61, "displacedphase"):
            tables = language(P["chart"])
            z = Q(P["designs"]["localsame"]["e"][0])
            prices = P["reports"]["localsame"][1]
            price = Q(prices[1][0] * T, PRICE)

            def line(j, a, flipped, *, t=tables, center=z, h=price):
                c, b, m, X, Y = t["bdi", "b", "e"][j]
                if flipped:
                    b, m = m, b
                s = -1 if m > 0 else 1
                L = abs(m) - 2000
                C = s * (c + b) - 2000
                R = s * (X, Y)[a] - 10
                U = (
                    center * (1 - center),
                    2 * center * (1 - center) / (1 + center) ** 2,
                )[a]
                slope = (1 - 2 * center, 2 * (1 - 3 * center) / (1 + center) ** 3)[a]
                return ((h - R) * U - C) / L - 1, (h - R) * slope / L

            for side, (j, r, k, s) in P["veto"].items():
                a, c = line(j, r, False)
                b, d = line(k, s, True)
                self.assertGreater(min(a, b), 0)
                self.assertLess(a * b, 2)
                self.assertEqual(side == "left", a * d + b * c > 0)
