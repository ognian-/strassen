"""Independent schedule, oracle, and endpoint checks for LIX."""

import unittest
from fractions import Fraction as Q
from itertools import product

from composition.fiftynine import clock


class Clock(unittest.TestCase):
    def test_interpolation(self):
        for i in range(90):
            a = Q(i, 400)
            self.assertEqual(
                clock.exponent(3, a),
                max(Q(58113, 78169), Q(58113, 65842) * (1 - a / (6 * clock.G))),
            )
            self.assertEqual(
                clock.exponent(5, a), min(1, max(Q(19371, 23317), 6 * clock.G - a))
            )
        self.assertEqual(clock.at(5, clock.A, False)["double_log_saving"], 1)
        self.assertEqual(
            clock.at(clock.STAR, 0, False)["double_log_saving"], Q(163, 4109)
        )
        self.assertEqual(
            clock.at(clock.STAR, 0, True)["double_log_saving"], Q(4272, 4109)
        )

    def test_grids(self):
        for i, j in product(range(101), range(19)):
            u, a = Q(i, 20), Q(j, 50)
            r = clock.exponent(u, a)
            k = r * (1 - clock.H)
            z = min(clock.G, k / u) if u else clock.G
            self.assertEqual(
                r, min(1, max(clock.G, 6 * clock.G - 5 * z) + max(0, u * z - a))
            )
            self.assertGreaterEqual(r, clock.G)
            self.assertLessEqual(z * u, k)

    def test_residues(self):
        n, p = 8, Q(1, 7)
        for h in range(1, n + 1):
            trials = clock.trials(n, h, p)
            cost = sum((1 - p) ** d * p * (1 + d // h) for d in range(n))
            self.assertEqual(trials["with_absence"], cost)
            self.assertEqual(trials["trials"] - cost, (1 - p) ** n * ((n + h - 1) // h))

    def test_fixed_population(self):
        a, b, c = clock.placement()
        self.assertEqual(sorted(a["schedule"]), sorted(b["schedule"]))
        self.assertLess(a["expected_suffix"], c["expected_suffix"])
        self.assertLess(c["expected_suffix"], b["expected_suffix"])

    def test_radial_reset(self):
        for depth in (1024, 10**7):
            for i in range(33):
                s = Q(i, 256)
                r = Q(1, depth) + s * s
                self.assertGreater(6 * (1 - r) ** 2, 4)
                self.assertGreater(6 * (1 - r) * (1 - r - 4 * s * s), 4)
        self.assertLess(2 * (Q(7, 100) + Q(1, 1000)) ** 2, Q(1, 64))
        self.assertLess(Q(16, 6) * (Q(1, 4096) + Q(1, 512)), Q(1, 100))

    def test_pair_area(self):
        # Opposite differences in two coordinate pairs have wedge 1/36.
        # Each is the sum of four signed areas, even after a translation.
        for x, y in product(range(-9, 10), repeat=2):
            v = [(a - x, b - y) for a, b in [(1, 0), (-1, 0), (0, 1), (0, -1)]]

            def wedge(a, b):
                return a[0] * b[1] - a[1] * b[0]

            self.assertEqual(
                sum(
                    (-1) ** (i + j) * wedge(v[i], v[j]) for i in (0, 1) for j in (2, 3)
                ),
                4,
            )

    def test_gap_exponents(self):
        # D/R grows by 2^14 per block of 38416 bits.
        b, h = clock.B, clock.H
        self.assertEqual(38416 * (h - b), 14)
        self.assertTrue(h / 2 > Q(3, 8))
        self.assertTrue(2 * h * b - 1 < h / 2)
        self.assertTrue(b * h > Q(1, 2))
        self.assertLess(
            h + Q(1, 20), min(6 * clock.G, b - Q(1, 2) + 5 * (b * h - Q(1, 2)))
        )

    def test_moving_sample(self):
        # Rational local model. Travelled displacement is p(s) in
        # units of smoothing width. Find it by monotone inversion.
        def p(x):
            return x**4 * (10 - 15 * x + 6 * x * x)

        for i in range(1, 101):
            x = Q(i, 100)
            self.assertTrue(x**4 <= p(x) <= 10 * x**4)
            self.assertGreaterEqual(x**3 * (40 - 75 * x + 36 * x * x), p(x) / x)
        for k in (64, 96):
            scale = 2 ** (k // 2)
            goal = Q(2 ** (k * 3 // 8), 200 * scale)
            lo, hi = Q(0), Q(1)
            for _ in range(90):
                middle = (lo + hi) / 2
                if p(middle) > goal:
                    hi = middle
                else:
                    lo = middle
            self.assertTrue(p(lo) <= goal <= p(hi) < 2 * goal)
            self.assertLess(hi - lo, Q(1, scale))

    def test_predictable_peeling(self):
        # Integrate the upper bounds 2^-l log(1+2^l)
        self.assertLess(sum(Q(i + 1, 2**i) for i in range(31)), 4)
        self.assertLess(Q(5, 4) ** 5, 4)
