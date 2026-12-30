import unittest

from composition.lvii_pilot.gln import separation as s


class SeparationTest(unittest.TestCase):
    def test_freshness(self):
        for i, j in [(0, 1), (0, 2), (1, 2)]:
            for d in range(20):
                w = d + (j - d) % 3
                t = 1 << w
                self.assertEqual(s.mask(i, t) ^ s.mask(j, t), t)
                self.assertEqual(t % (1 << d), 0)
        self.assertEqual(s.marker((1 << 60) - 1, 5), 28)
        self.assertEqual(s.family(3, True)["singleton_orders"][0], 1)

    def test_known_sizes(self):
        result = s.local(2, (0, 1), 2)
        self.assertEqual((result["fixed"], result["free"]), (3, 1))
        self.assertIsNone(s.panel(3, 1)["collision"])
        self.assertEqual(s.two_fail(5)["first_different"], 2)

    def test_coincident_rivals(self):
        self.assertEqual(s.local(3, (0, 0), 1)["fixed"], 2)
        self.assertEqual(s.local(3, (0, 0), 1)["free"], 0)
