import unittest

from composition.lvii_pilot.gln import fano as f


class Threshold(unittest.TestCase):
    def test_binary(self):
        for balanced, ranks in [(True, [8, 8]), (False, [7, 9])]:
            z = f.binary(3, balanced)
            self.assertEqual(z["ranks"], ranks)
            self.assertEqual(z["forced"], 19)
            self.assertIn(2, z["plane_minors"])
            self.assertEqual(z["other_minors"], [1] * 4)

    def test_ternary(self):
        z = f.ternary(5)
        self.assertEqual(z["ranks"], [13, 10, 10])
        self.assertEqual(z["forced"], 37)
        self.assertEqual(z["support"], [6, 6, 5, 5])
        self.assertEqual(z["plane_minors"].count(2), 3)

    def test_repeated_columns_and_sign(self):
        self.assertEqual(f.det([[0, 1], [1, 0]]), -1)
        self.assertEqual(f.det([[0, 0], [1, 1]]), 0)
        self.assertEqual(f.det([[1, 1], [1, 1]]), 0)
