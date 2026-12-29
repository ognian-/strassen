"""Exact address and guard checks for the anchored ring trial."""

from fractions import Fraction as Q
from unittest import TestCase

from composition.fiftyseven.displaced import LAPS, cutoff
from composition.fiftyseven.seampick import rational
from composition.lv_pilot.radius import guard, word


class Seam(TestCase):
    def test_exact_crossings(self):
        for j in range(3):
            y = Q(15 - j, 5)
            v = []
            for _ in range(68):
                a = y.numerator % 2
                v.append(a)
                y = (y * (1 + 2 * a) + a) / 2
            for cap in (70, 94):
                at, fee, tests = cutoff(j, cap)
                self.assertGreater(fee, cap)
                self.assertLessEqual(guard(v[: at - 1]), cap)
                self.assertEqual(guard(v[:at]), fee)
                for k in range(8, 69, 4):
                    w = word((2 ** (k - 2) - 1) ** 2 + 2 + j * ((2**k - 1) // 5), k)
                    self.assertEqual(w, rational(k, j))
                    self.assertEqual(w[:-1], tuple(v[: k - 1]))
                    self.assertNotEqual(w[-1], v[k - 1])
                    for s in ((), LAPS):
                        self.assertEqual(k in tests[len(s)], guard(w + s) <= cap)
