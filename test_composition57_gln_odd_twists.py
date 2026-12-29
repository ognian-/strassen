"""Odd periods and full comparison against direct failures."""

from itertools import combinations
from unittest import TestCase

from composition.lvii_pilot.gln import odd_twists as t


class TorsionTest(TestCase):
    def test_deletion(self):
        for n in (3, 5):
            H, _ = t.expected(n)
            codes = list(t.actual(n))
            for J in combinations(range(n * n), 3):
                q = sum(1 << i for i in J)
                self.assertEqual(
                    any(h & q == q for h in H), any(c & q == q for c in codes)
                )

    def test_extreme(self):
        for n in (3, 5, 7, 9):
            c = t.check(n)
            self.assertEqual(max(c["pairs_by_equal_slots"]), n)
            self.assertGreaterEqual(c["maximal"], 4 * n)

    def test_parabola(self):
        for n in (3, 5, 7, 11, 13, 17, 19):
            u = sum(1 << (i * n + i * i % n) for i in range(n))
            self.assertEqual(max((h & u).bit_count() for h in t.expected(n)[0]), 2)

    def test_exact_multiplicities(self):
        for n in (3, 5, 7, 9):
            counts = t.actual(n)
            self.assertEqual(set(counts), t.expected(n)[0])
            for m, number in counts.items():
                self.assertEqual(
                    number, n * n * (n - 1) // 2 if m.bit_count() == n else n
                )
