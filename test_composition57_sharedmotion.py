"""Independent group, word, and set-union checks at the meridians."""

import unittest
from itertools import product

from composition.fiftyfive import peripheral as p
from composition.fiftyseven._framegroup import Group
from composition.fiftyseven.orderwords import PAIR, area, compare, cyclic, difference
from composition.fiftyseven.sharedmotion import cuts, odd_cycle


class Words(unittest.TestCase):
    def test_substitutions(self):
        for e in ((-1, -1, 0, 2), (0, -2, -2, -2), (0, 0, 0, 3), (2, 0, 1, 1)):
            w = sum(
                (((i + 1) if v > 0 else -(i + 1),) * abs(v) for i, v in enumerate(e)),
                (),
            )
            a = (1, 2, -1)
            b = (2,)
            self.assertEqual(area(a) - area(b), 1)
            compare(w, a, b, (1, 1), 2)

    def test_cyclic(self):
        x, y = PAIR
        f = (2, -3, -1, 4, 3)
        a = p.inverse(f) + x + f
        b = f + y + p.inverse(f)
        self.assertEqual(cyclic(difference(a, b, 4)), cyclic(difference(x, y, 4)))

    def test_meridians(self):
        s = Group()
        for word in product((-1, 1, -2, 2), repeat=3):
            ops = tuple(v - 1 if v < 0 else v + 1 for v in word)
            f = (0, 5, 7, 9)
            got = s.action(f, word)
            self.assertEqual(
                got, tuple(s.read(f, p.motion((i,), ops)) for i in range(1, 5))
            )

    def test_double(self):
        g = Group()
        indices = [g.words.index(a) for a in ("BC", "CB")]
        readings = g.audit(*PAIR, indices)
        self.assertEqual(readings["histogram"], [[3, 3, 0, 48]])
        for i in indices:
            self.assertEqual(g.audit(*PAIR, [i])["worst"], [1, 0, 0])

    def test_orientation(self):
        v = [(0, 0, 1), (1, 0, 0), (1, 1, 1)]
        edges = [(i, j, 1) for i in range(3) for j in range(3) if i != j]
        self.assertTrue(odd_cycle(3, edges))
        self.assertEqual(len(cuts(v, edges, [0, 1])), 4)
        self.assertEqual(len(cuts(v, edges, [0, 1, 2])), 3)
        self.assertFalse(odd_cycle(3, [(0, 1, 1), (1, 2, 1)]))


if __name__ == "__main__":
    unittest.main()
