"""Check the value of an early count on the actual damaged games."""

import unittest
from functools import cache
from itertools import combinations as choose

from composition.fiftyfour.common import past
from composition.fiftythree.countcodes import build, charts


class TestSaved(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.D = past(55, "savedcount")
        cls.games = build()

    def test_strict_changes(self):
        D = self.D
        changes = [r for r in D["improvements"] if r[4] in (3, 4)]
        self.assertEqual(len(changes), 9)
        for h, q, e, k, kind, old, price, u, C, rows in changes:
            self.assertEqual(
                {d for d, *_ in rows},
                {
                    sum(3 << (2 * j) for j in v)
                    for i in range(1, h + 1)
                    for v in choose(range(5), i)
                },
            )
            self.assertLess(price, old)
            self.assertLessEqual(len(C), 1 << k)
            for i in e:
                V, _, cap, Q, Z = self.games[i]
                S = [
                    sum(
                        1 << l
                        for l, x in enumerate(V)
                        if Q >> l & 1 and g >> ((u & x).bit_count()) & 1
                    )
                    for g in C
                ]
                self.assertEqual(sum(S), Q)

                @cache
                def accepts(v, Z=Z, cap=cap):
                    return any(
                        all(
                            any(z >> j & 1 for z in G)
                            for j in range(v.bit_length())
                            if v >> j & 1
                        )
                        for G in choose(Z, cap)
                    )

                for d, *vs in rows:
                    self.assertEqual(len(vs), len(C))
                    for v, F in zip(vs, S, strict=True):
                        self.assertNotEqual(v, u)
                        self.assertLessEqual(v.bit_count(), price)
                        self.assertFalse(v & d & ~(1 << q))
                        for y in range(v.bit_count() + 1):
                            self.assertTrue(
                                accepts(
                                    sum(
                                        1 << j
                                        for j, x in enumerate(V)
                                        if F >> j & 1 and (x & v).bit_count() == y
                                    )
                                )
                            )

    def test_unrestricted_loss(self):
        # Even with an uncompressed first answer, choosing the second
        # mask without it fails. Test only triple losses.
        for pair, q in [((22, 137), 3), ((22, 135), None), ((48, 135), None)]:
            check = [charts(self.games[i]) for i in pair]
            rows = []
            for g in choose(range(5), 3):
                d = sum(3 << (2 * j) for j in g)
                if q is not None:
                    d &= ~(1 << q)
                rows.append([v for v in range(1024) if not v & d])
            for u in range(1024):
                self.assertTrue(
                    any(
                        not any(v != u and all(c(u, v) for c in check) for v in vs)
                        for vs in rows
                    )
                )

    def test_emergency_site(self):
        D = self.D
        self.assertEqual(
            D["permissions"], [[[22, 137], [2, 4, 8]], [[48, 137], [2, 4, 8, 16]]]
        )
        self.assertEqual(
            {tuple(e) for e, _ in D["individual_failures"]}, {(22, 135), (48, 135)}
        )
        self.assertEqual(D["summary"][2][1][2], [99] * 6 + [1, 1] + [99] * 2)
        self.assertEqual(D["summary"][2][2][0], [[0, 147], [1, 2], [2, 1], [99, 3]])
        for g in self.games.values():
            self.assertTrue(charts(g)(576, 128))
