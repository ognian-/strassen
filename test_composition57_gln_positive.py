import unittest

from composition.lvii_pilot.gln import positive as p


class PositiveTest(unittest.TestCase):
    def test_roundtrip(self):
        for q, r in [(2, 4), (3, 3), (5, 2)]:
            v = [(a * a - 6 * a + 2) % 11 - 5 for a in range(q**r)]
            self.assertEqual(
                p.inverse(q, r, p.read(q, r, v)), tuple(q ** (r - 1) * a for a in v)
            )
            bad = list(p.read(q, r, v))
            bad[0] = tuple(x + 1 for x in bad[0])
            with self.assertRaises(ValueError):
                p.inverse(q, r, bad)

    def test_plane_rescalings(self):
        q = 3
        v = [(x * y * z + x**2 * y + z) % 11 for x, y, z in p.grids(q, 3)]
        pl = p.planes(q, 3, p.read(q, 3, v))
        for (f, g), m in zip(p.frames(q, 3, 2), pl, strict=True):
            sums = [0] * q**2
            for x, n in zip(p.grids(q, 3), v, strict=True):
                sums[q * p.dot(q, f, x) + p.dot(q, g, x)] += n
            self.assertEqual(m, p.read(q, 2, sums))

    def test_empty_lines(self):
        self.assertEqual(p.classify(2, 2, 2)["denom_2"], 1)
        self.assertEqual(p.classify(3, 2, 2)["positive"], 45)
        for q in (2, 3, 5):
            self.assertEqual(p.boundary(q, 3)["negative_numerator"], -q)
        self.assertEqual(p.unusual(5)["numerator_histogram"][0], 12)
