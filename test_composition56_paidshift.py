"""Explicit paid calibration choices and simultaneous endpoint actions."""

import unittest
from fractions import Fraction as Q
from functools import cache

from composition.fiftysix import paidshift as s


class TestShift(unittest.TestCase):
    def test_public_sign(self):
        for r in [Q(0), Q(1, 8), Q(1, 4), Q(5, 8), Q(1), Q(9, 8), Q(5, 4)]:
            for n in range(2, 7):
                for l, u in [[-Q(1, 4), Q(1, 4)], [-Q(1, 4), 0], [0, Q(1, 4)]]:
                    best = s.regime(n, r, l, u, False)

                    @cache
                    def blocks(i, r=r, n=n, l=l, u=u):
                        if i == n:
                            return 0
                        return 1 + min(
                            (
                                blocks(k + 1)
                                for k in range(i, n)
                                if all(
                                    (k - j - l <= r or j + u - i <= r) for j in range(n)
                                )
                            ),
                            default=n + 1,
                        )

                    self.assertEqual(
                        blocks(0) if best else None, best[0] if best else None
                    )
                    if best is None:
                        self.assertGreater(blocks(0), n)

    def test_full(self):
        for joint, cost in [(True, 26), (False, 18)]:
            r = Q(1, 2)
            price, depth, _ = s.pay(11, r, Q(-1), Q(1), joint, 4)
            self.assertEqual((price, depth), (cost, 2))
            self.assertEqual(
                s.pay(11, Q(1), -Q(1, 4), Q(1, 4), joint, 2)[0], 9 if joint else 7
            )

    def test_identity(self):
        z = s.banks()
        times, _ = s.event(*z["sample"][5:7], 78)
        self.assertEqual(times, [3, 0, 11])
        self.assertEqual(sum(r[-1] for r in z["first"]), 936)
        for stop, d, pad, new, worst, total, size in z["first"]:
            if not stop:
                self.assertFalse(any((new, worst, total)))
            if worst:
                self.assertEqual((stop, d, pad, worst), (1, 6, 0, 2))

    def test_coupled_scripts(self):
        early, late = [[3, 7]], [[4, 6]]
        _, policy = s.event(early, late, 2)
        for h in range(1, 4):
            actual = policy(h)[-1]
            self.assertEqual(
                actual, [[4, 6]] if h == 1 else [[3 * h + 1, 7 * h + 4], [4 * h, 6 * h]]
            )
