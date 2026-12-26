"""Independent fee identities at and between boundaries of the height-18 tree."""

from fractions import Fraction as F
from itertools import product
from unittest import TestCase

from composition.fiftyfour._warmfees import bounds, height, outside, prices, vertices
from composition.fiftyfour._warmplans import source
from composition.fiftyfour.common import past
from composition.fiftyfour.heatcheck import direct


class ThreeFees(TestCase):
    def test_strict_windows(self):
        L = past(54, "changes")[1]
        cuts = [
            F(10, 3) - F(1, 101),
            F(10, 3),
            F(10, 3) + F(1, 101),
            F(11, 3),
            5,
            F(51, 10),
            6,
            F(61, 10),
        ]
        H = [L[j] for j in past(54, "feeplanes")["regions"]["full"]["short"]]
        for r, w, p in product([0, F(1, 3), 1, 2, 3], cuts, [0, F(1, 5), 1, 2]):
            P = (r, w, p)
            best = prices(H, P)
            pure = [prices(H, P, j) for j in (1, 2, 4)]
            for k, val in enumerate(best):
                improves = val >= 0 and all(Q[k] < 0 or val < Q[k] for Q in pure)
                four = r > 0 and w > F(10, 3) and w <= 6 and (r <= 1 or not p)
                five = r > 0 and w > 5 and w <= 6 and (r <= 2 or p <= 1)
                self.assertEqual(improves, k == 2 and (four or five))
                if improves:
                    self.assertEqual(val, 4 if four else 5)
        self.assertEqual(len(L), 510)

    def test_need_disclosure(self):
        study = past(54, "feeplanes")
        self.assertEqual(study["inheritance"], 222)
        self.assertEqual(
            [r["permissions"] for r in study["regions"]["full"]["permit"]],
            [[19], [19], [23], [7], [7], [7]],
        )
        L = past(54, "partitions")["drop"][1]
        for p, a, b in [
            ((F(3, 4), F(3, 2), F(1, 4)), 7, 9),
            ((F(7, 4), F(1, 2), F(5, 4)), 9, None),
        ]:
            v = [prices(L, p, j)[1] for j in [3, 5, 6]]
            self.assertEqual(min((z for z in v if z >= 0), default=None), b)
            self.assertEqual(prices(L, p)[1], a)
        self.assertEqual(len(past(54, "feeproof")), 310)

    def test_boundaries(self):
        game, _ = source()
        T = past(54, "changes")[1]
        for i in [0, 5, 39, 189, 190, 205, 206]:
            a, u, c, L, w = T[i]
            for P in vertices(bounds(L)):
                self.assertEqual(direct(game, w, P), (height(L, P), [a, u, c]))
        B = ((0, 1, 0, 0), (2, 0, 1, 1))
        self.assertIsNone(outside(B, (((0, 1, 0, 0),),)))
        e = outside(B, (((0, 0, 1, 0),), ((0, 0, 0, 1),)))
        self.assertEqual(e[0], 0)
        self.assertTrue(min(e[1:]) > 0)

    def test_monitor_continuations(self):
        game, _ = source()
        for d, k, V in past(54, "editmonitor"):
            seen = set()
            for i, path, x, rows in V:
                for h in range(4):
                    D = []
                    for seq, z, record, flags, w in rows[2 * h : 2 * h + 2]:
                        peak, (a, u, _c) = direct(game, w, [F(0)] * 3)
                        self.assertEqual([peak, a, u], record)
                        self.assertTrue(a <= 6 and peak <= 18)
                        self.assertEqual(seq[-1] & 3, h)
                        D.append(flags[0])
                    seen.add(tuple(D))
            self.assertEqual(len(seen), k)
            self.assertEqual(k, 8 if d == 2 else 4)
