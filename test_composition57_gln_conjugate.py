import unittest

from composition.lvii_pilot.gln import conjugate as c


class ConjugateTest(unittest.TestCase):
    def test_involution(self):
        for d in (2, 3, 5, 7):
            g = c.Words(d)
            for x in map(c.var, range(11)):
                self.assertEqual(g.sigma(g.sigma(x)), x)
            self.assertEqual(g.sigma(c.A), g.add(c.A, c.H))
            self.assertEqual(g.sigma(c.L), g.add(c.L, c.X, c.Z))

    def test_uniform(self):
        self.assertEqual(c.witness(6, 7, 3, "blocks")["different_entries"], [12] * 4)
        self.assertEqual(c.witness(1, 12, 2, "two")["different_entries"], [6] * 4)
        self.assertEqual(c.witness(2, 13, 2, "two")["different_entries"], [12] * 4)

    def test_detect_tamper(self):
        g = c.Words(3)
        f = [g.pair(3, 10, j, "signed") for j in (0, 1)]
        g.compare(f)
        f[0][1][0] = g.add(f[0][1][0], c.X)
        with self.assertRaises(AssertionError):
            g.compare(f)

    def test_rare(self):
        self.assertEqual(c.exceptional(2), [2, 36, 6])
        self.assertEqual(c.exceptional(3), [3, 56**2, 0])

    def test_boundaries(self):
        self.assertEqual(c.price(1, 101), 3)
        self.assertEqual(c.price(107, 2), 4)
        self.assertEqual(c.price(3, 11), 4)
        self.assertEqual(c.price(1, 33), 4)
        self.assertEqual(c.price(1, 27), 4)
        self.assertEqual(c.eight(3, 9)["ranks"], [1, 27])
        self.assertEqual(c.price(1, 15), 3)
        self.assertEqual(len(c.resolved()), 29)
        self.assertEqual(
            [b for b in range(2, 18) if c.price(b, 2) == 3], [2, 3, 4, 5, 6, 7, 9, 11]
        )
        self.assertEqual([b for b in range(3, 18) if c.price(b, 3) == 3], [4, 5, 7])
        self.assertEqual([b for b in range(4, 18) if c.price(b, 4) == 3], [5, 7])
        self.assertTrue(
            all(c.price(a, b) == 4 for a in range(5, 14) for b in range(5, 14))
        )
        with self.assertRaises(ValueError):
            c.price(0, 5)

    def test_thin_gaps(self):
        # Independent check of the exceptions left by the two orbit bounds.
        gaps = []
        for b in range(12, 56):
            d = next((k for k in range(2, b) if b % k == 0), 0)
            if d > 2 and b < 8 * d:
                gaps.append(b)
        self.assertEqual(gaps, [15, 21, 25, 35, 49])
        self.assertTrue(all(c.price(1, b) == 3 for b in gaps))

    def test_eisenstein(self):
        ii = (0, 1, 0, 0)
        z = (0, 0, 1, 0)
        self.assertEqual(c.mult(ii, ii), (-1, 0, 0, 0))
        self.assertEqual(c.mult(z, z), (-1, 0, -1, 0))
        self.assertEqual(c.mult(c.mult(z, z), z), (1, 0, 0, 0))
