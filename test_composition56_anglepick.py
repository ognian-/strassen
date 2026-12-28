"""Direct minimization over optional purchases and a literal comparison tree."""

import unittest
from collections import Counter
from itertools import product

from composition.fiftysix.anglepick import compare, fit
from composition.fortyseven.common import past


class TestAnglePick(unittest.TestCase):
    def test_fee(self):
        Z = past(56, "anglepick")
        self.assertEqual(len(Z), 16)
        for z in Z:
            for rows in z["rows"]:
                for menu in rows:
                    for m, price in enumerate(menu):
                        for total, bins in price:
                            for _, a, e, _, gross in bins:
                                self.assertEqual(gross, z["rent"] * a + 10 * e)
                            fixed = 64 * ((m >= 2) + (rows is z["rows"][1]))
                            self.assertEqual(
                                total,
                                z["fee"] * (fixed + sum(r[3] for r in bins))
                                + sum(r[4] for r in bins),
                            )
        self.assertEqual(Z[6]["risk"][0][0][0], -82)
        self.assertEqual(sum(x[0] for x in Z[6]["risk"][6]), 15)

    def test_purchase(self):
        for r in (3, 7):
            for f in (0, 5, 15):
                z = [
                    ((1, -1, 4), Counter([-1, -1])),
                    ((1, 1, 7), Counter([1] * 4 + [0])),
                ]
                actions = fit(z, r, f)

                def loss(x, a, r=r):
                    return (
                        sum(x.values()) * r
                        if a is None
                        else 10 * (sum(x.values()) - x[a])
                    )

                options = (-1, 0, 1, None)
                before = min(sum(loss(c, a) for _, c in z) for a in options)
                after = sum(min(loss(c, a) for a in options) + f for _, c in z)
                for x, _ in z:
                    self.assertEqual(actions(x, 1)[1], int(after < before))
                    self.assertEqual(actions(x, 3)[1], 0)

    def test_inspection(self):
        opts = (1, -1, None)
        for actions in product(opts, repeat=2):
            A = (1, actions)
            B = (3, (-1, None))
            for rent in (3, 5, 7, 10):
                data = [((), Counter([1])), ((), Counter([0]))]

                def path(z, A=A, B=B, rent=rent):
                    def cost(x):
                        return x[0] + sum(
                            rent if a is None else 10 * (a != b)
                            for a, b in zip(x[1], z, strict=True)
                        )

                    return cost(A) - cost(B)

                v = compare(A, B, data, rent)

                def solve(pts):
                    lo = min(map(path, pts))
                    hi = max(map(path, pts))
                    opt = max(0, min(-lo, hi))
                    for i in range(2):
                        if len({x[i] for x in pts}) > 1:
                            opt = min(
                                opt,
                                5
                                + max(
                                    solve([x for x in pts if x[i] == t])
                                    for t in (-1, 0, 1)
                                ),
                            )
                    return opt

                self.assertEqual(v[6], solve(list(product((-1, 0, 1), repeat=2))))
