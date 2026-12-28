"""Client addresses via direct subsets and original game replies."""

import unittest
from itertools import combinations

from composition.fiftyfive import savedcount as lv
from composition.fortyseven.common import past


class Menus(unittest.TestCase):
    def test_cover(self):
        D = past(56, "clientmenus")
        needs = [m for m in range(1, 64) if m.bit_count() == 2]
        for h, q, f, b, prices, items, plan in D["cover"]:

            def complete(chosen):
                return all(any(m & r == m for r in chosen) for m in needs)

            if plan is None:
                self.assertFalse(complete(items))
            else:
                self.assertEqual(len(plan), prices[-1])
                self.assertTrue(complete(plan))
                self.assertFalse(
                    any(complete(alt) for alt in combinations(items, len(plan) - 1))
                )
                if h == 2:
                    self.assertIn(q, (7, 8))
                    self.assertEqual(len(plan), 3)

    def test_responses(self):
        D = past(56, "clientmenus")
        games = lv.build()
        _, ok = lv.direct(games)
        for key, plans in D["examples"]:
            h, q, f, b = key
            reserve = 1 << (q - 1)
            live = (
                [(x | reserve) for d in range(1, h + 2) for x in lv.stocks(d)]
                if f
                else [reserve]
            )
            for subset, a, u, C, rows in plans:
                self.assertLessEqual(len(C), 2**a)
                self.assertEqual(len(rows), len(C) if b else 1)
                for j, part in enumerate(C):
                    for left, v in zip(live, rows[j if b else 0], strict=True):
                        self.assertEqual(v & left, v)
                        self.assertNotEqual(v, u)
                        self.assertLessEqual((v.bit_count()).bit_length() + a, 2)
                        for i, k in enumerate(D["active"]):
                            if subset >> i & 1:
                                self.assertTrue(ok(k, u, part, v))
        self.assertTrue(all(ok(k, 576, j, 128) for k in games for j in (1, 2, 4)))

    def test_price(self):
        D = past(56, "clientmenus")
        singles = [(key, plans) for key, plans in D["examples"] if len(plans) == 1]
        self.assertEqual([x for x, v in singles], [[0, 7, 1, 1], [1, 7, 1, 1]])
        for key, v in singles:
            self.assertEqual(max(len(set(z)) for z in v[0][-1]), key[0] + 2)
