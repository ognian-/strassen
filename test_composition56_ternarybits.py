import itertools
import unittest
from fractions import Fraction as Q
from math import sqrt

from composition.fiftysix import ternarybits as t


class Bits(unittest.TestCase):
    def test_distance_code(self):
        for a, b, c in itertools.product(range(8), repeat=3):
            if all((x ^ y).bit_count() >= 2 for x, y in [(a, b), (a, c), (b, c)]):
                self.assertEqual(len({n.bit_count() % 2 for n in [a, b, c]}), 1)
        for m in range(2, 13):
            self.assertEqual(t.code(m), m * m)

    def test_thresholds(self):
        for rho in [Q(k, 5) for k in range(4)] + [Q(3, 4)]:
            alpha = sqrt((1 + rho) / 2)
            beta = sqrt((1 - rho) / 2)
            split = (1 - beta) / (2 * alpha)
            _, lo, hi, u, v = t.cap(rho)
            split_width = alpha * split + beta * (1 + sqrt(1 - split**2))
            self.assertLess(2 * lo / t.S, split_width)
            self.assertLess(split_width, 2 * hi / t.S)
            self.assertAlmostEqual(
                split_width, 1 - alpha * split + beta * sqrt(1 - split**2)
            )
            u, v = Q(u), Q(v)
            d = Q(2 * lo, t.S)
            for x, y in itertools.product((-1, 1), repeat=2):
                P = [(x, rho * x), (-x * u, y * v), (-x * u, -y * v)]
                self.assertTrue(
                    all(i * i + j * j - 2 * rho * i * j <= 1 - rho * rho for i, j in P)
                )
                self.assertTrue(
                    all(
                        max(abs(i - k), abs(j - l)) > d
                        for (i, j), (k, l) in itertools.combinations(P, 2)
                    )
                )
            self.assertLess((d - v) ** 2, (1 - rho) / 2)

    def test_haar_spectrum(self):
        import numpy as np

        G = np.array(
            [
                [5 if a == b else 4 - (a ^ b).bit_length() for b in range(16)]
                for a in range(16)
            ]
        )
        self.assertTrue(
            np.allclose(np.linalg.eigvalsh(G), [2] * 8 + [4] * 4 + [8] * 2 + [16] * 2)
        )
