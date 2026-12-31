"""Verify the affine regret covers on the whole charge axis."""

import json
from fractions import Fraction as Q
from unittest import TestCase

from composition.campaign59 import ARCHIVE


class TestPages(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ARCHIVE / "coldpages.json").read_text())
        cls.banks = cls.data["pages"]
        cls.price = json.loads((ARCHIVE / "pageprice.json").read_text())

    def test_grid(self):
        for bank in self.banks:
            R = bank["offers"]
            # All possible disclosed fee subsets covered with at most k names.
            margins = [
                [h * p + a - b for p, b in enumerate(bank["bills"])] for h, a, *_ in R
            ]
            for k, (g, _) in enumerate(bank["menus"], 1):
                for price in (g - 1, g):
                    masks = {
                        sum(1 << i for i, d in enumerate(v) if d <= price)
                        for v in margins
                    }
                    cover = {0}
                    for _ in range(k):
                        cover = {i | m for i in cover for m in masks}
                    self.assertEqual((1 << len(bank["bills"])) - 1 in cover, price == g)

    def test_all_real(self):
        S, L = [b["offers"] for b in self.banks]
        for name, cases in [
            ("small", [(S, S)]),
            ("large", [(L, L)]),
            ("early", [(S, S), (L, L)]),
            ("fixed", [(S, L)]),
        ]:
            for k, (value, plan, _) in enumerate(self.price[name], 1):
                prev = Q(0)
                for a, b, opts in plan:
                    self.assertEqual(prev, Q(a))
                    self.assertGreater(Q(b), Q(a))
                    for (offers, rival), i in zip(cases, opts, strict=True):
                        h, g, *_ = offers[i]
                        for x in map(Q, [a, b]):
                            self.assertLessEqual(
                                h * x + g - min(t * x + w for t, w, *_ in rival),
                                Q(value),
                            )
                    prev = Q(b)
                self.assertEqual(prev, 9)
                self.assertLessEqual(len(plan), k)
        self.assertEqual(
            list(map(len, [self.price[m] for m in ["small", "large", "early"]])),
            [3, 6, 8],
        )
        h, g, *_ = L[19]
        self.assertEqual((h, g), (84, 234543))
        for x in [Q(11, 3), Q(119, 31), Q(15, 4)]:
            prices = [t * x + w for t, w, *_ in L]
            self.assertEqual(h * x + g, min(prices))
            self.assertEqual(
                prices.count(min(prices)), {Q(11, 3): 3, Q(119, 31): 2, Q(15, 4): 1}[x]
            )

    def test_orders(self):
        for name, value in [("none", Q(6457, 16)), ("hint", Q(3223, 8))]:
            T = self.data["readers"][name]
            gain, x, y, terms = T["max"]
            self.assertEqual(value, Q(gain))
            self.assertEqual(sum(map(Q, terms)), 0)
            for (p, n, u), z in zip(T["lines"], terms, strict=True):
                self.assertEqual(Q(p) - n * Q(x) - u * Q(y), Q(z))
