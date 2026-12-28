"""Recompute the charged grids and test the right-label obstructions."""

import unittest
from collections import Counter
from itertools import combinations, pairwise, product

from composition.fiftyfour._cubics import recipe
from composition.fiftyfour._vertex import local
from composition.fiftyfour.common import past
from composition.fiftysix.toruslocks import Board, ids, switch
from composition.fiftythree.barriers import loads


class Grid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board = Board()
        cls.r = past(56, "toruslocks")
        B, M = local(1, 3)
        f = [B[j] for j in past(54, "rightgaps")["orders"][0][1]] + list(M)
        cls.words = [
            [recipe(t) for t in ((1, 2, 0), (0, 1, 2), (2, 1, 0), (0, 2, 1))],
            [f, f[::-1]],
        ]

    def grid(self, P, i, a, b, paid):
        D = self.board

        def gaps(x, choice):
            y = int(x >= 16)
            W = self.words[y][choice]
            T = local(y, 3)[1]
            cost = {}
            live = set()
            for u, g in enumerate(loads(W)):
                K = frozenset(live)
                cost[K] = max(cost.get(K, 0), g)
                if u < len(W) and W[u] in T:
                    live.add(D.ports[x][T.index(W[u])])
            return list(cost.items())

        S = set()
        for v in P[:i]:
            S.symmetric_difference_update(D.ports[v])
        return max(
            f + g + len((S ^ X ^ Y) - set(paid))
            for (X, f), (Y, g) in product(gaps(P[i], a), gaps(P[i + 1], b))
        )

    def test_adjacent(self):
        D = self.board
        for i, (a, b, fee, u, v, E, n) in enumerate(self.r["adjacent"]["prices"]):
            self.assertEqual(D.order[i : i + 2], (a, b))
            self.assertEqual(0 if i not in (25, 27) else 17, n)
            self.assertEqual(
                fee,
                min(
                    self.grid(D.order, i, x, y, [])
                    for x in range(len(self.words[int(a >= 16)]))
                    for y in range(len(self.words[int(b >= 16)]))
                ),
            )
            for k in range(len(E) + 1):
                self.assertEqual(fee - k, self.grid(D.order, i, u, v, E[:k]))
        self.assertEqual(
            Counter(z[2] for z in self.r["adjacent"]["prices"]),
            {35: 1, 36: 2, 37: 15, 38: 5, 39: 8},
        )

    def test_paths(self):
        D = self.board
        exterior = self.r["exterior"]
        covered = set()
        for x, y in exterior["disjoint"]:
            self.assertFalse(set(x) & set(y))
            for w in (x, y):
                self.assertEqual(len(set(w)), len(w))
                self.assertEqual(
                    {w[1], w[-1]}, {16 + D.edges[e][1] for e in D.ports[w[0]][1:]}
                )
                for a, b in pairwise([*w, w[0]]):
                    self.assertIn((min(a, b), max(a, b) - 16), D.edges)
            covered.add((x[0], y[0]))
        self.assertEqual(len(covered), 108)
        for a, b, q in exterior["share"]:
            self.assertTrue(q)
            self.assertEqual(
                q,
                sorted(
                    {16 + D.edges[e][1] for e in D.ports[a][1:]}
                    & {16 + D.edges[e][1] for e in D.ports[b][1:]}
                ),
            )
            covered.add((a, b))
        self.assertEqual(covered, set(combinations(range(16), 2)))

    def test_head(self):
        D = self.board
        for a, b in combinations(range(32), 2):
            P = (a, b, *(t for t in D.order if t not in (a, b)))
            count = int(a < 16) + int(b < 16)
            _fee, i, j, extra = D.cross(P, 0)
            for k in range(count + 1):
                self.assertEqual(
                    self.grid(P, 0, i, j, ids(extra)[:k]), 32 + 3 * count - k
                )
            if count == 2 and P[2] < 16:
                self.assertTrue(
                    all(
                        (D.star[a] | D.star[b] | f).bit_count() >= 7
                        for f in D.moves[P[2]]
                    )
                )
        for e, route in self.r["first"]["extra"]:
            start = (12, 15, *D.order[2:])
            P = start
            for i in route:
                _, x, y, _ = D.cross(P, i, 1 << e)
                self.assertLessEqual(self.grid(P, i, x, y, [e]), 37)
                P = switch(P, i)
            self.assertEqual(P, switch(start, 0))

    def test_signals(self):
        D = self.board
        for i in (25, 27):
            x, y = D.order[i : i + 2]
            before = frozenset(t for t in D.order[:i] if t >= 16)
            todo = [before]
            seen = {before}
            S = D.cut(t for t in D.order[:i] if t < 16)
            for p in todo:
                for r in D.right:
                    j = D.star.index(r)
                    z = p ^ {j}
                    if z in seen:
                        continue
                    T = D.cut(p)
                    charge = min(
                        ((T ^ S ^ t) & ~r).bit_count() + int(0 < (S ^ t) & r < r)
                        for t in D.moves[x]
                    )
                    if charge <= 3:
                        todo.append(z)
                        seen.add(z)
            self.assertEqual(len(todo), 17)
            self.assertNotIn(before | {y}, seen)
