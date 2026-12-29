import unittest

from composition.lvii_pilot.gln import apartments as a


class Apartments(unittest.TestCase):
    def test_building(self):
        _, A, c = next(a.all_through())
        r = a.check(A, c, (3, 6))
        self.assertEqual(r["inclusion"], {1: 1, 3: 2, 6: 2, 18: 1})
        self.assertEqual(r["antipodes"], 1)

    def test_flag(self):
        A = list(a.flags4())
        self.assertEqual(len(A), 64)
        self.assertEqual(len({t for ap in A for t in ap}), 315)
        self.assertEqual(len(set.intersection(*map(set, A))), 1)

    def test_double(self):
        _, A, c = next(a.all_through())
        with self.assertRaises(AssertionError):
            a.check(A + A, c, (4, 16))
