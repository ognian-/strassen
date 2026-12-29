from collections import Counter
from fractions import Fraction
from itertools import product
from math import cos, gcd, sin, tau
from unittest import TestCase

from composition.fiftyseven import fivelogs as fv
from composition.fiftyseven.logturns import S, waves
from composition.fortyseven.common import past


class RealLogs(TestCase):
    def test_cells(self):
        for r in past(57, "logturns"):
            self.assertEqual(sum(m for _, m, _ in r["groups"]), 595)
            self.assertEqual(len(r["groups"]), 29)
            for _, _, hist in r["groups"]:
                self.assertEqual(sum(Fraction(n, w) for w, n in hist), 1)
        for t in (0, 1, 2, 7, 9, 38, 43, 137, 702, 1108, 2551):
            for k in (1, 3, 7, 11):
                self.assertAlmostEqual(
                    waves(t, 1408, k, True) / S, cos(tau * k * t / 1408), delta=2 / S
                )
                self.assertAlmostEqual(
                    waves(t, 1408, k, False) / S, sin(tau * k * t / 1408), delta=2 / S
                )

    def test_bit_order(self):
        B, n = fv.masks()
        r = past(57, "fivelogs")
        self.assertEqual(n, r["anchor"])
        self.assertLess(Fraction(r["tail"]), Fraction(4, 10000))
        self.assertEqual(r["tests"][-1], [1408, 1280, 0])

        def val(s, q):
            t = tau * s
            return abs(cos(11 * t) - q * (sin(t) + sin(2 * t) / 16 - sin(3 * t) / 128))

        for j in (0, 1, 13, 143, 242, 313, 701, 1112, 1407):
            for k in (0, 1, 27, 83, 123, 271, 451, 702, 703):
                for b, q0 in enumerate(reversed(fv.STEPS)):
                    q = q0 / 1000
                    a = k / fv.M
                    turn = a + (j + 0.5) / fv.FINE
                    guard = (11 + 1.2 * abs(q)) * 22 / (7 * fv.FINE)
                    v = (B[j] >> (b * fv.M + k)) & 1
                    self.assertEqual(v, max(val(a, q), val(turn, q) + guard) < 0.8879)

    def test_half(self):
        r = past(57, "mirrorlog")
        self.assertEqual(r["unit"], [[1, True], [6, False]])
        self.assertEqual([k for k, A, B, v in r["gate"] if A == B], [3, 6])
        self.assertFalse(any(z[-1] for z in r["gate"]))
        for (m, n), pairs in zip(((6, 35), (21, 10)), r["marked"], strict=True):

            def points(d):
                return [i for i in range(210) if gcd(i, 210) == 210 // d]

            labels = sorted(
                [[(x - y) % 210, x] for x, y in product(points(m), points(n))]
            )
            self.assertEqual(labels, pairs)
            self.assertEqual(Counter(d for d, x in pairs), Counter(points(210)))
        self.assertEqual(r["margin"][0][-1], [11, 3])
        self.assertEqual(r["gate"][0][1:3], [[12] * 4, [14, 10, 10, 14]])
