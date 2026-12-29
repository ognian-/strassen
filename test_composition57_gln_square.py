import unittest

from composition.lvii_pilot.gln import square as s


class Square(unittest.TestCase):
    def test_parallel(self):
        p = s.graph(180, 0)
        self.assertEqual(len(p["chords"]), 2)
        self.assertEqual(len(p["pairs"]), s.direct(180))
        self.assertTrue(all(not s.graph(r, 0)["chords"] for r in range(30, 180)))

    def test_bands(self):
        for r, c, n in [(5670, 0, 10), (5850, 1, 6), (6552, 1, 11), (6600, 0, 12)]:
            self.assertEqual(len(s.graph(r, c)["chords"]), n)
            self.assertEqual(s.graph(r, 2)["chords"], [])

    def test_formula(self):
        for r in (60, 96, 180, 360, 6600):
            for centre in (1, 2):
                for t in range(1 - r, r + 1):
                    for i in range(4):
                        label = centre + 4 * r * r + (2 * i - 3) * r + t
                        self.assertEqual(s.lower(t, r, centre), bool(label % 2))
