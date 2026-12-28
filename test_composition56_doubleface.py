"""Recompute the pivot guards and replay the legal quadratic program."""

from itertools import combinations
from unittest import TestCase

from composition.fiftyfive.coflags import compatible
from composition.fiftyfour.common import past
from composition.fiftyfour.pivots import Filtration
from composition.fiftysix.doubleface import ORDERS, V, cost, order
from composition.fiftythree.atlas import quadratic
from test_composition55_coflags import leaders


class Projected(Filtration):
    def __init__(self, key, bias, special):
        super().__init__(key[0])
        self.order = order(key, bias, special)


class Guards(TestCase):
    def test_orders(self):
        g, _ = quadratic()
        for key in ORDERS:
            X = Projected(key, False, False)
            a, _ = leaders(g, X)
            for bias, special in ((True, False), (True, True), (False, True)):
                Y = Projected(key, bias, special)
                Y.verify()
                b, _ = leaders(g, Y)
                self.assertTrue(compatible(a, b, X, Y))

    def test_corner(self):
        data = past(56, "doubleface")
        X = data["leaders"][V][1]
        for trial in data["trials"]:
            self.assertEqual(
                len([s for s, n in trial["initial"].items() if n == 0]), 14
            )
            # Ignore all lexicographic ties. The strict guards already suffice.
            self.assertEqual(
                [cost(V, True, True), max(cost(q, True, True) for q in X)], [9005, 5999]
            )
            feasible = {
                frozenset(q for i, q in enumerate(X) if 1 << i & m)
                for m, _ in trial["biased"]["rows"]
            }
            self.assertEqual(len(feasible), 8)
            large = 0
            for w, m in data["masks"].items():
                if cost(w, True, True) < 9005:
                    continue
                allowed = [q for i, q in enumerate(X) if (m >> i) & 1]
                large += len(allowed) >= 8
                for subset in combinations(allowed, 8):
                    self.assertNotIn(frozenset(subset), feasible)
            self.assertEqual(large, 14)
