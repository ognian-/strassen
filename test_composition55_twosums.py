from itertools import combinations
from math import comb
from unittest import TestCase

from composition.fiftyfive import twosums as T


class TwoSums(TestCase):
    def test_supply_and_waiver(self):
        for s in (3, 4):
            for n, k, t in [
                (s + 2, 1, s),
                (11, 6, 9),
                (11, 8, s),
                (14, 11, 40),
                (10, 9, 6),
                (5, 3, s),
            ]:
                for e in (0, 1, None):
                    a, c = T.make(n, k, t, e, s, (31, 3))
                    self.assertEqual(
                        len(c),
                        max(
                            [k + 1]
                            + [
                                i
                                + min(
                                    t + 2 - (e is not None and i > e),
                                    comb(n - i, k - i),
                                )
                                for i in range(k)
                            ]
                        ),
                    )
                    active = set()
                    for S in combinations(range(n), k):
                        errors = [
                            i
                            for i, (p, L, b) in enumerate(c)
                            if (p is not None and p not in S)
                            or sum(a[j][u] for j in L for u in S) > b
                        ]
                        self.assertTrue(errors)
                        if len(errors) == 1:
                            active.update(errors)
                    self.assertEqual(len(active), len(c))
                    self.assertEqual(
                        [L for p, L, b in c if len(L) == 2], [(0, 1), (s - 2, s - 1)]
                    )

    def test_sharp_uniform_price(self):
        for s in (3, 4):
            for gap in (1, 19):
                a = [[gap + 3 if i == j else 1 for i in range(s)] for j in range(s)]
                for u, v in [(0, 1), (s - 2, s - 1)]:
                    for j in range(s):
                        a[j].append(gap + 2 if j in (u, v) else 1)
                c = [(None, (j,), gap + 2) for j in range(s)] + [
                    (None, p, gap + 4) for p in [(0, 1), (s - 2, s - 1)]
                ]
                self.assertEqual(T.certify(a, c, 1)[0], [(j,) for j in range(s + 2)])
