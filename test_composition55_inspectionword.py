"""Small full-tree controls independent of the all-negative reduction."""

import unittest
from itertools import combinations_with_replacement, product

from composition.fiftyfive.inspectionword import family, word
from composition.fiftyfour.quotes4 import direct


class Inspections(unittest.TestCase):
    def test_binary(self):
        for A in combinations_with_replacement(product((0, 1), repeat=3), 3):
            for d in range(7):
                self.assertEqual(word(A, 0, d)[0], direct(A, 0, d)[0])

    def test_growing(self):
        for m in (3, 4):
            A = family(m)
            p, seq = word(A, 1, 2 * m + 1)
            self.assertEqual(p, 100 * m)
            self.assertEqual(seq[0], m)
            self.assertEqual(
                sorted(seq), [j for j in range(m, 2 * m) for _ in range(2)]
            )
            self.assertGreater(word(A, 1, 2 * m)[0], p)
