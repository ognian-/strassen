"""Recompute small books without orbit reduction or monotone pruning."""

from itertools import combinations, product
from unittest import TestCase

from composition.fiftyfive.twodrops import best, catalog, penalties, relax


def literal(words, b):
    masks = set()
    for i, j in combinations(range(b), 2):
        keep = 2**b - 1 - (1 << i) - (1 << j)
        for w in words:
            masks.add(sum(1 << l for l, u in enumerate(words) if u & keep == w & keep))
    return sum(
        1 << x for x in range(1, 1 << len(words)) if any(x & y == x for y in masks)
    )


class Books(TestCase):
    def test_cells(self):
        opt = catalog(3)
        for b in (2, 3, 4):
            for distinct in (False, True):
                P = {
                    literal(w, b)
                    for w in product(range(2**b), repeat=3)
                    if not distinct or len(set(w)) == 3
                }
                self.assertEqual(
                    {x for x in P if not any((y != x and (x & y) == y) for y in P)},
                    set(opt[b, distinct]),
                )

    def test_late_weighted(self):
        P = catalog(6)
        for i in range(6):
            d = [j % 2 + (j != i) for j in range(6)]
            T = penalties(6, "late", d, "site")
            self.assertGreaterEqual(best(P[4, False], T)[0], 3)
            if i == 1:
                self.assertEqual(best(relax(6, 4, 0), T)[0], 2)
                self.assertEqual(best(P[4, False], T)[0], 3)

    def test_direct(self):
        for n, b in ((3, 5), (6, 6)):
            P = catalog(n)
            for distinct in (0, 1):
                for code in P[b, distinct].values():
                    self.assertTrue(
                        all((u ^ v).bit_count() >= 3 for u, v in combinations(code, 2))
                    )
                self.assertTrue(
                    all(
                        any((u ^ v).bit_count() < 3 for u, v in combinations(w, 2))
                        for w in P[b - 1, distinct].values()
                    )
                )
