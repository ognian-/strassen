"""Literal request subsets, clipped chambers, and the presence dictionary."""

from itertools import product
from unittest import TestCase

from composition.fiftyfive.contingent import difference
from composition.fiftyseven import northdegree as nd
from composition.fiftyseven.northgame import NORTH, first, prices, side
from composition.fiftyseven.requesttypes import accept, groups, kind
from composition.fiftysix.raystrip import profile, strip
from composition.fiftysix.returnface import minimal


class North(TestCase):
    def test_pivot_masks(self):
        for j in range(5):
            V = strip([j, (j + 3) % 5])
            for i in range(5):
                U = [x for x in V if x[3] % 5 == i]
                n = len(U)
                boxes = list(nd.leaves(U))
                table = []
                for b in range(1 << n):
                    x = [r for k, r in enumerate(U) if b >> k & 1]
                    ok = profile(x, True) is not None
                    table.append(int(ok))
                    self.assertEqual(
                        sum(a & b == a and b & ~(a | c) == 0 for a, c in boxes), int(ok)
                    )
                stats = nd.ball(U)
                self.assertEqual(stats[1], sum(table))
                d = max(t.bit_count() for t, v in enumerate(difference(table)) if v)
                self.assertEqual(stats[3], d)

    def test_cost(self):
        for j in range(5):
            P = strip([0, j])
            T = []
            for w in range(1024):
                U = [r for i, r in enumerate(P) if w >> i & 1]
                T.append(int(profile(U, True) is None))
            F = minimal(T)
            self.assertEqual(side(F, NORTH, False), F)
            self.assertEqual(side(F, NORTH, True), F)
            d, s, _x, _y = prices(F)
            self.assertEqual(d, min(first(F, i)[0] for i in range(10)))
            self.assertEqual(s, min(first(F, i)[1] for i in range(10)))

    def test_classes(self):
        for N, count in enumerate((12, 16, 36, 368), 1):
            catalog, tags = groups(N)
            self.assertEqual(len(tags), count)
            if N == 4:
                for k, v in tags.items():
                    self.assertTrue(accept(v))
                    for a in v:
                        self.assertEqual(kind(*a, N), k)
                for x, y in product(range(5, 625, 5), repeat=2):
                    a, b = (x + 1, 0), (y + 1, 0)
                    if kind(*a, 4) == kind(*b, 4):
                        self.assertEqual(
                            [accept((a, t)) for t in catalog if t[1] % 5 == 0 and t[1]],
                            [accept((b, t)) for t in catalog if t[1] % 5 == 0 and t[1]],
                        )
