"""Independent power balances and gradient-only local tests."""

import unittest
from fractions import Fraction as Q
from itertools import product

B = Q(11, 14)
H = B + Q(1, 14**3)
G = B * (1 - H)


class TestChronology(unittest.TestCase):
    def test_scales(self):
        c = (1 - H) / H
        u_star = 5 * (1 - H) / (6 * G - H)
        self.assertEqual(u_star, Q(20545, 4272))
        self.assertEqual(5 / u_star - 1, Q(163, 4109))
        # Equalize the grid price with the price of processing one
        # recursively recovered child, k below the full branching power.
        for u in (c, Q(1), Q(3), Q(4), u_star):
            a = 6 * G / (5 + u * H / (1 - H))
            k = a * u
            r = k / (1 - H)
            self.assertEqual(H * r, 6 * G - 5 * a)
            self.assertEqual(r, 6 * G - (5 - u) * a)
            self.assertLessEqual(a, G)
            self.assertLessEqual(k, 1 - H)
            if u == 3:
                self.assertEqual(2 * r, Q(58113, 32921))
            if u == c:
                self.assertEqual(r, G * (1 + u))
        self.assertGreater(B - Q(1, 2) + 5 * (B * H - Q(1, 2)) - H, Q(5, 100))
        self.assertLess(Q(5, 4) ** 5, 4)

    def test_announced(self):
        # A designated child is purchased once, so r pays the grid directly.
        low = (6 * G - 1) * Q(3, 5)
        r = 6 * G / (1 + Q(5, 3) * (1 - H))
        high = r * (1 - H)
        self.assertTrue(0 < low < high < 1 - H)
        self.assertEqual(2 * r, Q(116226, 78169))
        for eta in [low, (low + high) / 2, high]:
            exponent = 6 * G - Q(5, 3) * eta
            self.assertGreaterEqual((1 - H) * exponent, eta)
            self.assertGreater(exponent, G)
            self.assertLessEqual(exponent, 1)
        self.assertEqual((6 * G - Q(5, 3) * low), 1)

    def test_entrance_lines(self):
        # Recover an unknown centre by intersection of the rays obtained
        # at two different times. Toy local W=8, D=1, with no global tree.
        for sign, d in product((1, -1), (Q(5, 4), Q(13, 5), Q(17, 8))):
            x = sign * {Q(5, 4): Q(3, 4), Q(13, 5): Q(12, 5), Q(17, 8): Q(15, 8)}[d]
            self.assertEqual(d * d, 1 + x * x)
            self.assertTrue(0 < Q(3, 4) - d / 8 < 1)
            self.assertLess(d * d + 1, 8**2)
            centre = (Q(420), Q(-359))
            p = (centre[0] + x, centre[1])
            q = (p[0], p[1] + 1)
            # Direction is known up to independent positive multipliers.
            a = (7 * x, 0)
            b = (x / 5, Q(1, 5))
            v = (q[1] - p[1]) / b[1]
            u = (p[0] - q[0] + v * b[0]) / a[0]
            self.assertEqual((p[0] - u * a[0], p[1]), centre)
            self.assertEqual((q[0] - v * b[0], q[1] - v * b[1]), centre)

    def test_departure(self):
        for depth in (Q(4), Q(100), Q(10**12)):
            previous = None
            for j in range(64):
                r = Q(j, 100)
                v = (1 + r * r) / depth
                # Differentiate U(A,Z) at fixed Z directly.
                lam = 1 - 3 * (1 - v) ** 2 + 2 * (1 - v) ** 3
                mag = 6 * (1 - v) ** 2 * r
                if previous is not None:
                    self.assertGreater(lam, previous[0])
                    self.assertGreater(mag, previous[1])
                previous = lam, mag
