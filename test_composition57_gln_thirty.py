import unittest

from composition.lvii_pilot.gln import jumps as j
from composition.lvii_pilot.gln import thirty as t


class Thirty(unittest.TestCase):
    def test_witness(self):
        cost = j.all_missing(j.omit(t.MISSING), 1)
        self.assertEqual(max(cost), 9)

    def test_sets(self):
        self.assertEqual(len(list(t.lows(2))), 12)
        self.assertEqual(len(list(t.lows(1))), 1)

    def test_independent(self):
        self.assertEqual(t.review(14)["boards"], 50)
