"""Check the exact groups, all mandatory masks and the extension."""

import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.fiftyseven.rightsets_marks import branch, instance


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign59/jacobipuncture.json"
            ).read_text()
        )

    def test_graph(self):
        for r in self.data["graphs"]["profiles"]:
            cols = {sum(1 << v for v, fee, k in hits) for i, j, hits in r["forcing"]}
            cuts = sorted(
                m for m in cols if not any(w != m and w & m == w for w in cols)
            )
            self.assertEqual(cuts, r["all"]["cuts"])
            for k, num, mask in r["all"]["best"].values():
                self.assertTrue(all(x & mask for x in cols))
            self.assertEqual(r["all"]["best"]["count"][0], 3)

    def test_cycle(self):
        A = self.data["graphs"]["extension"]["offer"]
        edges = {
            (i, j)
            for i, j in combinations(range(4), 2)
            if any(x >> (2**i - 1) & 1 and x >> (2**j - 1) & 1 for x in A)
        }
        self.assertEqual(edges, {(0, 2), (0, 3), (1, 2), (1, 3)})

    def test_exact(self):
        D = self.data["marks"]
        S = D["mask"]
        states, bit, done, _ = instance(1)
        self.assertEqual(D["seven"].bit_count(), 7)
        for group in D["results"]:
            self.assertEqual(group["paths"][2], 14)
            for (p, m, e, w), (a, b, y, A, B, K, t, j) in group["lower"][2]:
                self.assertIn(A, branch(states, S, a, bit)[1])
                self.assertIn(B, branch(states, A, b, bit)[1])
                self.assertEqual(B, D["seven"])
                for g in branch(states, B, y, bit)[1]:
                    self.assertTrue(
                        (done(g, 2) or done(g, 3)) and done(g, 0) and done(g, 1)
                    )

    def test_all_upper_trees(self):
        from composition.fiftyeight.rightsets_marks import charge
        from composition.fiftyseven.rightsets_marks import cash, options

        D = self.data["marks"]
        states, bit, done, old = instance(1)
        prefix = ((516, 1), (129, 0))
        self.assertEqual(charge(prefix, bit), (5, 0, 0))
        self.assertEqual((old[0], old[2][0]), (4 * 516 + 1, 4 * 129))

        def solved(G):
            return (done(G, 2) or done(G, 3)) and done(G, 0) and done(G, 1)

        def charge_node(U, H, warm, cert, due, used, x, k, t=0):
            r = bool(x & used)
            h, m, e, _, c, d = options(x, warm, cert, due, r, 5 - len(H), bit, k, 0)
            live, parts = branch(states, U, x, bit)
            if t:
                self.assertTrue(r)
                y = H[t - 1]
                self.assertTrue(cash(x, y, live, bit))
                seen = {(v & y).bit_count() for i, v in enumerate(states) if U >> i & 1}
                self.assertEqual(len(seen), 1)
                Q = branch(states, U, x ^ y, bit)[1]
                self.assertEqual(Q if x > y else Q[::-1], parts)
                h += (x ^ y).bit_count() - x.bit_count()
            return (
                h,
                m.bit_count(),
                e,
                parts,
                ((*H, x), k, c, d, x if r else used | x),
                r,
            )

        for g in D["results"]:
            for f, rows in enumerate([*g["trees"], g["exact"]]):
                for (p, m, e, w), ((a, b, y, A, B, K, t, j), (extra, arms)) in rows:
                    self.assertEqual(len({t, j} - {0}), w)
                    self.assertTrue(not t or not j or j in (t, 4))
                    if f == 1:
                        self.assertEqual(B.bit_count(), 7)
                    if f >= 2:
                        self.assertEqual(B, D["seven"])

                    def side(U, N, params, h, stage=2, p=p, f=f):
                        if N == 0:
                            self.assertTrue(solved(U) if stage == 2 else done(U, stage))
                            return 0
                        if stage == 2 and (done(U, 2) or done(U, 3)):
                            self.assertEqual(N[0], -2)
                            return sum(side(U, N[u + 1], params, h, u) for u in (0, 1))
                        if stage != 2:
                            self.assertFalse(done(U, stage))
                        self.assertLess(len(params[0]), 5)
                        dh, dm, de, parts, next_params, _ = charge_node(
                            U, *params, *N[:2]
                        )
                        self.assertLessEqual(h + dh, max(15, p))
                        self.assertEqual(dm, 0)
                        kids = N[2:] if f == 3 else [0] * len(parts)
                        return de + sum(
                            side(v, z, next_params, h + dh, stage)
                            for v, z in zip(parts, kids, strict=True)
                        )

                    params = ((516, 129), 0, 0, 3, 516 | 129)
                    cost = [5, 0, 0]
                    er = 0
                    last = False
                    for i, (U, z, T, slot) in enumerate(
                        ((D["mask"], a, A, 0), (A, b, B, t), (B, y, None, j))
                    ):
                        self.assertFalse(done(U, 2) or done(U, 3))
                        dh, dm, de, parts, params, r = charge_node(
                            U, *params, z, K[i], slot
                        )
                        self.assertTrue(not slot or last)
                        last = r
                        cost = [q + u for q, u in zip(cost, (dh, dm, de), strict=True)]
                        if i == 2:
                            self.assertTrue(all(map(solved, parts)))
                            break
                        self.assertIn(T, parts)
                        for V, arm in zip(parts, arms[i], strict=True):
                            if V == T:
                                self.assertEqual(arm, -1)
                            else:
                                er += side(V, arm, params, cost[0])
                    self.assertEqual(er, extra)
                    self.assertEqual(cost, [p, m, e])
