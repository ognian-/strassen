import unittest

from composition.lvii_pilot.gln import signed_plane as s


class OddPlanes(unittest.TestCase):
    def test_minimum(self):
        for d in range(3):
            z = s.check(3, 5, d)
            self.assertEqual(z["slots"], [15 + d, 19 - d])
            self.assertEqual(z["binary_pairs"], 13 * 6)
            self.assertEqual(z["rows"], 38)

    def test_boundary_of_first_split(self):
        for p, q, d in ((5, 7, 2), (5, 7, 3), (7, 11, 4)):
            z = s.check(p, q, d)
            self.assertEqual(z["rows"] - sum(z["slots"]), p + 1)

    def test_orientation(self):
        e, f, r, c = s.mesh(8)
        self.assertEqual(len(f), 14)
        self.assertTrue(all(len(r[k]) == 2 for k in e))
        self.assertEqual(sum(v[-1] for v in c.values()), 3)
        self.assertEqual(e["b3"], (3, 4))
        self.assertEqual(e["b4"], (4, 1))
