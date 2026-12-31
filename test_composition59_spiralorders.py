import itertools
import unittest
from fractions import Fraction

from composition.fiftyseven.rightsets import read


class Fees(unittest.TestCase):
    def test_savings(self):
        D = read("spiralorders", 59)
        cases = D["hint"]["cases"]
        self.assertEqual(sum(map(Fraction, D["hint"]["peak"])), Fraction(457, 2))
        self.assertTrue(
            all(
                Fraction(a[1][0]) >= Fraction(b[1][0])
                for a, b in itertools.pairwise(cases)
            )
        )
        self.assertEqual(cases[-1][1][0], "0")
