"""End cylinders and sign transport."""

from itertools import product
from unittest import TestCase

from composition.fortyseven.common import past
from composition.sixtythree.guards import LETTERS, legal


class Checks(TestCase):
    def test_ends(self):
        g = past(66, "guardsends")
        W = g["words"]
        self.assertEqual(sum(map(len, W)), 56)
        masks = set()
        for a, b in product(LETTERS, repeat=2):
            q = tuple(x for x in W if legal(b + x + a))
            masks.add(q)
            n, t = g["panes"][a + b]
            self.assertEqual(n, len(q))
            if n == 7:
                self.assertEqual(len(t), 35)
                self.assertTrue(min(t) > 0)
            else:
                self.assertGreater(t, 0)
        self.assertEqual(len(masks), 16)

    def test_overlap(self):
        data = past(66, "guardsrank")
        counts = data["visits"]
        for i in range(3):
            self.assertEqual(counts[i][-1], counts[i + 3][-1])
        w = data["colors"]
        for i, j in product(range(16), repeat=2):
            if (i ^ j).bit_count() == 2:
                self.assertNotEqual(w[i], w[j])
        self.assertEqual(counts[6][-1][1][-2:], [16, 13])
