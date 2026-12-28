"""Cross-check early loads against literal reorderings on small plans."""

from itertools import combinations
from unittest import TestCase

import numpy as np

from composition.fiftyfour.common import past
from composition.fiftysix.pullfirst import boundaries, maximize, prices


class Pull(TestCase):
    def test_subsets(self):
        for seed in range(24):
            costs = {
                tuple((seed + 11 * j + 13 * i + i * j) % 9 for i in range(9)): 6
                + (j * seed + 9) % 15
                for j in range(8)
            }
            allowed, selected, _, _ = maximize(9, costs)
            legal = [
                w
                for h in range(10)
                for w in combinations(range(9), h)
                if all(sum(r[i] for i in w) <= b for r, b in costs.items())
            ]
            self.assertIn(tuple(selected), legal)
            self.assertEqual(len(selected), max(map(len, legal)))
            self.assertEqual(allowed, tuple(w[0] for w in legal if len(w) == 1))

    def test_actual_orders(self):
        p = [set(), set(), set(), set(), {0, 2}, {1, 3}, {4, 5}]
        e = {6}
        W = np.asarray([[2, 5], [2, 4], [12, 7], [6, 2], [8, 5], [8, 5], [6, 4]])
        A = [[0, 2, 4, 1, 3, 5, 6], [1, 3, 5, 0, 2, 4, 6]]

        def bill(o, k):
            return max(sum(W[i, k] for i in q) for q in boundaries(p, e, o))

        for d in range(8):
            caps = [bill(o, k) + d for k, o in enumerate(A)]
            offer = {
                "prefix": 0,
                "pair": [[i, -1, 0, -1] for i in (0, 1)],
                "selector": [1],
            }
            got = prices(p, e, W, A, 1, [0, False, *caps, offer])
            legal = []
            for h in range(5):
                for w in combinations(range(4), h):
                    if all(
                        bill([*w, *(x for x in o if x not in w)], k) <= caps[k]
                        for k, o in enumerate(A)
                    ):
                        legal.append(w)
            self.assertEqual(max(map(len, legal)), len(got[6]))
            self.assertIn(tuple(got[6]), legal)

    def test_all(self):
        p = past(56, "pullfirst")
        out = p["groups"]
        for code, (U, C, V, replays) in p["common"].items():
            G = out[code + "0"] + out[code + "1"]
            self.assertEqual(U, sorted(set.intersection(*(set(r[5]) for r in G))))
            self.assertEqual(len(V), C[len(V[0])])
            self.assertEqual(len(replays), len(G))
            self.assertEqual(all(not z[2] for _, z in replays), bool(C[-1]))
            self.assertTrue(all(not a[2] for a, b in replays))
        self.assertEqual(19, sum(map(len, out.values())))
        for G in out.values():
            for e, m, a, b, n, F, J, bill, allcost, _, _ in G:
                self.assertEqual(max(0, bill[0] - a, bill[1] - b), bill[2])
                self.assertEqual(0, bill[2])
                self.assertLessEqual(len(F), n)
                self.assertTrue(set(J) <= set(F))
                self.assertEqual(len(J) < len(F), bool(allcost[2]))
