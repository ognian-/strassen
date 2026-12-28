"""Literal first-pass liveness with an optional fresh repeated vertex."""

import unittest
from itertools import combinations

import numpy as np

from composition.fiftyfive.orderbank import boundaries, literal
from composition.fiftyfour.common import past
from composition.fiftysix.latebranch import Bank, letters


class Late(unittest.TestCase):
    def test_windows(self):
        p = [set(), set(), {0, 1}, {0, 1}, {2, 3}, {1, 2}, {3, 4, 5}]
        e = {2, 4, 6}
        W = np.asarray([[2, 1], [9, 1], [7, 2], [5, 18], [4, 2], [2, 8], [6, 1]])
        orders = [[0, 1, 2, 3, 4, 5, 6], [1, 0, 3, 2, 5, 4, 6], [0, 1, 2, 5, 3, 4, 6]]
        bank = Bank(p, e, W, orders, 1)
        replay = []
        for plan, value in bank.data:
            i, g, j, _ = plan
            pre, out, o = literal(p, e, orders[i], g, j)
            V = np.vstack([W, W[g]]) if g >= 0 else W
            Q = list(boundaries(pre, out, o))
            B = np.max([V[list(s)].sum(axis=0) for s in Q], axis=0)
            self.assertTrue(np.array_equal(value, B))
            replay.append((plan, o, Q, V))
            for h in range(len(p) + 1):
                _, d = bank.head(h, plan)
                need = set(out)
                for k in o[h:]:
                    need.update(pre[k])
                self.assertEqual(set(letters(d)), set(o[:h]) & need)
        cases = {}
        for (one, o, A, X), (two, u, B, Y) in combinations(replay, 2):
            cap = tuple(
                int(x)
                for x in np.minimum(
                    bank.profiles[[t for t, v in bank.data].index(one)],
                    bank.profiles[[t for t, v in bank.data].index(two)],
                )
            )
            h = 0
            for i, j, x, y in zip(o, u, A, B, strict=False):
                if i != j or i == len(p) and one[1] != two[1]:
                    break
                if any(X[list(x | y)].sum(axis=0) > cap):
                    break
                h += 1
            cases[cap] = max(h, cases.get(cap, 0))
        for (a, b), m in cases.items():
            r = bank.census(a, b, 1, False)
            if "single" not in r:
                self.assertEqual(r["prefix"], m)

    def test_rejections(self):
        for rows in past(56, "latebranch")["groups"].values():
            for e, m, a, b, r in rows:
                if r["prefix"] is None:
                    continue
                history = {k: z for k, *z in r["search"]}
                at = r["prefix"]
                self.assertIn(at + 1, history)
                self.assertEqual(history[at + 1][-1], history[at + 1][-2])
                self.assertLess(history[at][-1], history[at][-2])
                self.assertLessEqual(r["peaks"][0], a)
                self.assertLessEqual(r["peaks"][1], b)
