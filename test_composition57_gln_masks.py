import unittest
from fractions import Fraction as F

from composition.lvii_pilot.gln import masks as m


class Masks(unittest.TestCase):
    def test_modulus(self):
        for h in range(1, 5):
            for k in (24, 72, 96, 120, 168, 240, 336, 408, 720):
                self.assertEqual(m.capacity(k, h), m.direct(k, h))
        self.assertEqual(m.least(3, 2), 240)

    def test_double(self):
        x, y = m.finite(120, 2)["views"]
        self.assertEqual(x, y)
        self.assertEqual(m.phase(240, 13), (1, 1, 1))
        self.assertEqual(m.finite(240, 2)["views"][1]["cumulant"], "1/64")

    def test_band(self):
        self.assertEqual(m.correlation(1, 3), F(-1, 3))
        self.assertEqual(m.correlation(2, 6), F(-1, 3))
        self.assertEqual(m.correlation(2, 3), 0)
        self.assertEqual(len(set(m.paths()["monochromatic"])), 8)

    def test_observer(self):
        self.assertEqual(m.angles(100)["split"], 11)
        self.assertEqual(m.angles(5)["law"][0]["111"], 0)
