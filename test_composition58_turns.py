"""Check both signs of the deformation and the mixed polarizations."""

import unittest
from fractions import Fraction
from itertools import combinations

from composition.fiftyeight import exterior as p
from composition.fortyseven.common import past


class TestTurns(unittest.TestCase):
    def test_opening(self):
        from composition.fiftyeight.turns import root

        data = past(58, "turns")
        ts = []
        for lower, upper in data["roots"]:
            a, b = map(Fraction, (lower, upper))
            self.assertLess((4 * a**3 - 4 * a - 1) * (4 * b**3 - 4 * b - 1), 0)
            ts.append(float(a + b) / 2)
        for _, lo, hi in data["slope_intervals"]:
            self.assertGreater(
                min(abs(Fraction(lo)), abs(Fraction(hi))), Fraction(35, 100)
            )
            self.assertGreater(Fraction(lo) * Fraction(hi), 0)
        for e, n in [(0, 9), (-0.0001, 0), (0.0001, 0)]:
            x = [root(t, k, e) for k in range(3) for t in ts]
            products = [a * b * c for a, b, c in combinations(x, 3)]
            self.assertEqual(sum(abs(v - 4) < 1e-8 for v in products), n)
        for _, a, b in data["inverse_norms"]:
            self.assertLess(max(a[1], b[1]), 4)

    def test_rank_with_first_pair_paid_early(self):
        s = p.vectors()
        old = [p.multiply(p.outer(a, u), p.outer(b, v)) for a, b in s for u, v in s]
        current = [
            (p.outer(a, u), p.outer(b, v))
            for a, b in s
            for u, v in (p.rotate(*s[j]) for j in (0, 1, 2, 5))
        ]
        added = [p.multiply(*z) for z in current[2:]]
        tar = [p.outer(a, b, 16) for a in p.requested(False) for b in p.requested(True)]
        for i in range(2):
            a, b = s[i + 1]
            u, v = s[6]
            for sign in (-1, 1):
                added.append(p.mixed(current[i], (p.outer(a, u), p.outer(b, v)), sign))
                rank = p.Basis().include(old + added)
                self.assertEqual(
                    p.Basis().include(old + added + tar) - rank, 2 - i - int(sign == 1)
                )
        self.assertEqual(past(58, "exterior")[-1][-1], [30, 30, 14, 2, 16])
