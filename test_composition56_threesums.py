import unittest
from itertools import combinations
from math import comb

from composition.fiftysix.threesums import EDGES, make, spread, verify


class PrivateInstallations(unittest.TestCase):
    def replay(self, n, k, t, e, g, delta):
        rows, V = make(n, k, t, e, g, delta)
        best = max(
            [k + 1]
            + [
                r + min(t + 3 - int(e is not None and r > e), comb(n - r, k - r))
                for r in range(k)
            ]
        )
        self.assertEqual(len(V), best)
        self.assertEqual([x for _, x, _ in V if len(x) == 2], list(EDGES[g]))
        self.assertTrue(all(x > 0 for row in rows for x in row))
        self.assertTrue(all(x >= 0 for _, _, x in V))
        covered = set()
        for S in combinations(range(n), k):
            failed = {
                i
                for i, (site, P, cap) in enumerate(V)
                if (site is not None and site not in S)
                or sum(rows[x][j] for x in P for j in S) > cap
            }
            self.assertTrue(failed)
            if len(failed) == 1:
                covered.update(failed)
        self.assertEqual(covered, set(range(best)))

    def test_supply(self):
        for g in EDGES:
            for n, k, t, e in (
                (3, 2, 6, 0),
                (7, 4, 8, 1),
                (13, 10, 15, None),
                (15, 12, 22, 2),
            ):
                self.replay(n, k, t, e, g, (10**11, 3, 111))

    def test_graphs(self):
        def degree(E):
            return tuple(sorted(sum(i in p for p in E) for i in range(6)))

        self.assertEqual(
            {degree(E) for E in combinations(list(combinations(range(6), 2)), 3)},
            {degree(E) for E in EDGES.values()},
        )
        self.assertEqual(len(verify()), 126)

    def test_spread_general_graph(self):
        E = list(combinations(range(5), 2))
        d = list(range(1, 11))
        rows, V = spread(E, d, 6)
        for i, row in enumerate(rows):
            D = max((w for p, w in zip(E, d, strict=True) if i in p), default=0)
            self.assertEqual(max(row) - min(row), D + 2 if D else 1)
        for j in range(len(V)):
            self.assertEqual(
                [
                    i
                    for i, (_, P, cap) in enumerate(V)
                    if sum(rows[l][j] for l in P) > cap
                ],
                [j],
            )
