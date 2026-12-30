import unittest

from composition.lvii_pilot.gln import probe_space as g


class Probes(unittest.TestCase):
    def test_involution(self):
        for x in ((1, 2, 3), (-7, 1, 1), (3, 3, 2)):
            self.assertEqual(g.star(g.star(x)), x)
            self.assertEqual(g.star(g.ratio(x)), g.neg(g.ratio(x)))

    def test_multiplicity(self):
        z = g.two_rows([(0, 2, 2)] * 4, [(24, 0, 1)] * 6)
        self.assertEqual(z["multiplicities"], [24] * 4)

    def test_sectors(self):
        self.assertEqual(g.one_row((1, 2, 3), (3, 3, 0)), "sum")
        self.assertEqual(g.one_row((1, 2, 3), (5, 3, 0)), "difference")
