"""Independent endpoint bottlenecks and a detour with free late protection."""

import unittest
from itertools import combinations, pairwise

from composition.fiftyfour._dispatch import Station, legal
from composition.fortyseven.common import past


class Protected(unittest.TestCase):
    def test_graph(self):
        R = past(55, "livechanges")
        T = [frozenset(map(tuple, c)) for c in R["corners"]]
        p = Station()
        for prefix, b, _, i, j, answers in R["routes"]:
            if not answers:
                self.assertEqual((b, j), (1016, 3))
                continue
            for fixed, (_, value, _, route, _) in enumerate(answers):
                H = [frozenset(map(tuple, w)) for w in route]
                self.assertTrue(H[0] <= T[i] and H[-1] <= T[j])
                self.assertTrue(all(legal(u | v) for u, v in pairwise(H)))
                D = []
                for U in H:
                    Y = p.active(U)
                    self.assertLessEqual(p.cost(Y), b)
                    D.append(
                        {
                            e
                            for e in Y
                            if (not prefix or e[1] < 246) and p.cost(Y - {e}) > b
                        }
                    )
                self.assertEqual(
                    value, len(set.union(*D)) if fixed else max(map(len, D))
                )

    def test_no_detour(self):
        p = Station()
        for i, j in combinations((0, 1, 2), 2):
            R = past(55, "livechanges")
            a, b = [frozenset(map(tuple, R["corners"][l])) for l in (i, j)]

            def first(K):
                return [p.cost(p.active(K - {v})) for v in K]

            self.assertEqual(max(min(first(a)), min(first(b))), 1016)
