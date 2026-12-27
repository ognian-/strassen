"""Independent width and necessary-condition checks for the high suffix."""

from itertools import product
from math import comb
from unittest import TestCase

from composition.fiftyfive.fourrow import widths


class Widths(TestCase):
    def test_components(self):
        rows = (3, 9, 26, 89)
        V = [[comb(j, k) for k in rows] for j in range(225)]
        for n, bits in widths():
            self.assertEqual(
                [sum(v).bit_length() for v in zip(*V[: n + 1], strict=True)], bits
            )
        self.assertEqual(
            [sum(v).bit_length() for v in zip(*V, strict=True)], [27, 57, 116, 215]
        )
        for j in range(83, 225):
            d = [x.bit_length() for x in V[j]]
            self.assertTrue(
                all(b - a <= bound for a, b, bound in zip(d, d[1:], (41, 66, 119)))
            )

    def test_high_prefix(self):
        # The fourth coefficient forces the leading sign without lower tests
        # through 178. Test the actual last eight bits for every new index.
        for n in range(89, 179):
            self.assertGreater(comb(n, 89), sum(comb(j, 89) for j in range(89, n)))
        for n in range(220, 225):
            v = [comb(j, 89) for j in range(n - 7, n)]
            h = sum(comb(j, 89) for j in range(89, n - 7))
            vals = [
                comb(n, 89) + sum(i * j for i, j in zip(c, v, strict=True))
                for c in product(range(-1, 2), repeat=7)
            ]
            self.assertLess(min(vals), 0)
            self.assertTrue(any(abs(x) <= h for x in vals))
            self.assertGreater(sum(abs(x) > h for x in vals), len(vals) // 2)
