import unittest

from composition.lvii_pilot.gln import clock_ring as c


class ClockRing(unittest.TestCase):
    def test_integration(self):
        with self.assertRaises(ValueError):
            c.integrate((1, -1, 0), 1, True)
        with self.assertRaises(ValueError):
            c.integrate((0, 0, 0, 0), 2, True)
        x = (3, 0, 1, 1, 1, 2, 2, 3, 7)
        y = c.difference(c.difference(c.difference(x, 1), 2), 1)
        self.assertEqual(c.invert(c.shift(y, -2)), x)

    def test_integral_panels(self):
        for d in (1, 2, 3, 5, 8):
            for k in range(1, d + 1):
                self.assertGreater(c.trial(d, k, 9, c.random.Random(d)), 0)
        self.assertEqual(c.boundary(9)["ranks"], [9, 1])

    def test_smith(self):
        self.assertEqual(c.direct(5, 5, 3)["torsion"], 3**8)
        self.assertEqual(c.direct(4, 4, 5)["torsion"], 5**5 * 2**4)
        self.assertEqual(c.direct(4, 3, 5)["torsion"], 5**3)
