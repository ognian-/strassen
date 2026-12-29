"""Independent ordered expansion and inverse-edge controls on the historical deck."""

import unittest
from collections import Counter
from itertools import product

from composition.lvii_pilot.gln import deck as d
from composition.route_words import magnus


class DeckTests(unittest.TestCase):
    def test_magnus(self):
        for v in d.trees().values():
            z = magnus(v, 2)
            w, a = d.observables(d.walk(v))
            self.assertEqual(
                tuple(z.get((j,), 0) for j in range(4)), tuple(3 * b for b in w)
            )
            self.assertEqual(a, tuple(z.get(key, 0) % 3 for key in d.PAIRS))
            self.assertEqual(a, tuple(-z.get(key[::-1], 0) % 3 for key in d.PAIRS))
            self.assertEqual(d.observables(d.walk(v, (1, 0, 1, 2))), (w, a))

    def test_generators(self):
        I = d.generators()
        for i, v in enumerate(I):
            w, a = d.observables(d.walk(v))
            self.assertEqual(w + a, tuple(int(i == j) for j in range(10)))
            for h in range(1, 4):
                t = d.high(v, h, False)
                u = d.high(v, h, True)
                self.assertEqual(u, d.add(w, t))
                if h > 1 or i < 4:
                    self.assertEqual(t, d.O)
                for kind in (False, True):
                    self.assertEqual(d.high(v + d.reverse(v), h, kind), d.O)
        for a, b in product(I, repeat=2):
            for c in (False, True):
                self.assertEqual(
                    d.high(a + b, 1, c), d.add(d.high(a, 1, c), d.high(b, 1, c))
                )

    def test_conjugate(self):
        for i in range(1, 5):
            for v in d.generators():
                u = (i,) + v + (-i,)
                self.assertEqual(d.observables(d.walk(v)), d.observables(d.walk(u)))
                for c in (False, True):
                    self.assertEqual(d.high(u, 1, c), d.high(v, 1, c))

    def test_norm(self):
        for i, v in enumerate(d.generators()):
            g = Counter()
            for u in product(range(3), repeat=4):
                g.update(d.walk(v, u))
            if i >= 4:
                self.assertFalse(any(g.values()))
            else:
                self.assertEqual(
                    {key: t for key, t in g.items() if t},
                    {(z, i + 1): 3 for z in product(range(3), repeat=4)},
                )


if __name__ == "__main__":
    unittest.main()
