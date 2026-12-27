from functools import cache
from itertools import combinations
from unittest import TestCase

from composition.fiftyfive.mixpack import Price, pools, verify
from composition.fiftyfour.common import past


class MixPack(TestCase):
    def test_literal_splits(self):
        for t in (2, 5):
            n = 5
            model = Price(n, t, pools(n))

            @cache
            def scan(E, model=model, n=n):
                best = 1 + model.s + int(model.by[list(E)].sum(axis=0).min())
                for j in range(n):
                    a = tuple(i for i in E if j in model.E[i])
                    b = tuple(i for i in E if j not in model.E[i])
                    if a and b:
                        best = min(best, scan(a) + scan(b) + 4 + len(E) * model.m)
                return best

            charges = []
            for g in (4, 2):
                distance = [
                    min(y - x, n - y + x) if g == 2 else y - x for x, y in model.E
                ]
                for r in range(1, g):
                    for left in combinations(range(1, g + 1), r):
                        a = tuple(i for i, d in enumerate(distance) if d in left)
                        b = tuple(i for i, d in enumerate(distance) if d not in left)
                        charges.append(model.rows + g + scan(a) + scan(b))
            row = past(55, "mixpack")[6 + t]["weights"][0]
            self.assertEqual(min(charges), sum(row["unit"][1][:2]))

    def test_real_bill(self):
        r = past(55, "mixpack")
        self.assertEqual(
            [(t["n"], t["t"], t["oracle_gap"]) for t in r if t["oracle_gap"]],
            [(5, 2, 18), (9, 2, 22)],
        )
        a, b = r[-1]["weights"]
        self.assertEqual(a["gain"][-1][1], "1187/1173")
        self.assertEqual(b["gain"][0][0], "649/663")
        model = Price(9, 5, pools(9))
        for i, (tr, base, install, mode, tree, expected) in enumerate(a["unit"]):
            service, fee, bits = verify(model, mode, tree, bool(i), False)
            self.assertEqual([service, fee + install, bits], [expected, base, tr])
            self.assertEqual(fee + install + bits, [87778, 87764][i])
