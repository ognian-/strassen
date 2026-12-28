from itertools import product
from unittest import TestCase

from composition.fiftysix import twothirds as w


class Windows(TestCase):
    def test_jets(self):
        for p, q in [(2, 1), (-2, 1), (3, 2), (1, 2)]:
            for x in product("END", repeat=4):
                exact = [
                    sum(w.DIG[x[(j + i) % 4]] * p**j * q ** (3 - j) for j in range(4))
                    for i in range(4)
                ]
                self.assertEqual(exact, w.jets(x, p, q))

    def test_cycles(self):
        for n in range(3, 10):
            records = {}
            for t in product("01", repeat=n):
                key = tuple(sorted(w.deck(t, (2 * n + 2) // 3 + 1).items()))
                rep = min(t[j:] + t[:j] for j in range(n))
                self.assertEqual(records.setdefault(key, rep), rep)

    def test_three(self):
        for h in range(2, 7):
            a, b = w.pair(h)
            aa, bb = w.jets(a), w.jets(b)
            self.assertEqual(
                next(i for i in range(1, len(a) + 1) if w.deck(aa, i) != w.deck(bb, i)),
                12 * h - 7,
            )
            self.assertNotEqual(aa[6 * (2 * h - 1) + 1], bb[6 * (2 * h - 1) + 1])
