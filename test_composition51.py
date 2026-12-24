"""Independent finite checks for Campaign LI."""

import json
import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import factorial

from composition.campaign51 import ARCHIVE, PANELS, run
from composition.campaign51_pilot import path
from composition.fiftyone.histories import preimage
from composition.fiftyone.persistent import SH, cut, host, join
from test_composition49 import target, tensor
from test_composition50 import descendants, prices


def saved(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


class Campaign51(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(PANELS), 49)
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for panel in PANELS:
            self.assertTrue(saved(panel), panel)

    def test_two_blocks(self):
        T = host()
        sh, S = join(SH, [T] * 2, T[16], True)
        self.assertEqual(tensor(sh, S), target(sh))
        self.assertEqual(prices(sh, S, 1, 2, (4, 4), (8, 8)), [58, 56, 54])
        self.assertEqual(len(saved("persistent")["pivots"]), 21)
        self.assertEqual(saved("persistent")["states"], 67)

    def test_partial_simplification(self):
        from composition.fifty.growth import profile

        T = host()
        for d in [1, 2]:
            c, U = cut(SH, T, d)
            _, (p,) = cut(SH, (T[16],), d)
            blocks = descendants(U)
            for pair in product(blocks, repeat=2):
                s, t = join(c, pair, p, True)
                self.assertEqual(profile(s, t), [[len(t)]] * 3)
                self.assertEqual(tensor(s, t), target(s))
                self.assertEqual(
                    descendants(t),
                    frozenset(
                        join(c, R, p, True)[1] for R in product(*map(descendants, pair))
                    ),
                )

    def test_live(self):
        for n, rows in saved("path"):
            for _, (path_cost, star) in rows:
                self.assertEqual(path_cost, [6, 7])
                self.assertEqual(star, [n + 4, n + 5])

    def test_calendar(self):
        W, (solo, joint, *_) = saved("calendar")["counter"]
        R = [(1, 2, 3), (0, 1), (0, 1, 2), (2, 3)]
        n = [1, 1, 2, 1]

        def options(d):
            return list(
                product(*(list(map(set, combinations(r, k - d))) for r, k in zip(R, n)))
            )

        def cost(L):
            return sum(
                W[i][t] for i, r in enumerate(L) for t in r - (L[i - 1] if i else set())
            )

        pairs = [
            (cost(x) + cost(y), all(b <= a for a, b in zip(x, y)))
            for x, y in product(options(0), options(1))
        ]
        self.assertEqual((min(pairs)[0], min(v for v, b in pairs if b)), (solo, joint))
        self.assertEqual((solo, joint), (8, 9))
        self.assertTrue(all(x[0] == x[1] for _, _, x in saved("calendar")["cases"]))

    def test_matching_capacity(self):
        from composition.rival_pilot import delayed_colors, horizon, visits

        for row in saved("allocation"):
            t, s = row["t"], row["sign"]
            v = visits(t, s, [horizon(t)])[horizon(t)] if s else delayed_colors(t, 3, 4)
            self.assertEqual(dict(row["counts"]), Counter(v))
            m, levels, arcs = row["joint"]
            self.assertEqual(
                m,
                min(
                    sum(bool(x & 1) for x in v),
                    sum(bool(x & 2) for x in v),
                    sum(bool(x) for x in v) // 2,
                )
                // 4,
            )
            A, B, D = Counter(), Counter(), Counter()
            for i, j, r, z in arcs:
                self.assertIn((i - j) % 81, [3**r, 81 - 3**r])
                A[i] += z
                B[j] += z
                D[r] += z
            self.assertEqual([D[i] for i in range(4)], levels)
            self.assertEqual(min(levels), m)
            for i in range(81):
                c = Counter(v[i::81])
                self.assertLessEqual(max(A[i] - c[1], 0) + max(B[i] - c[2], 0), c[3])
            self.assertTrue(all(a == b for a, b in row["individual"]))

    def test_incoming(self):
        for t in range(8):
            starts = {}
            for x in range(1, 24 * (1 << t) + 1):
                starts.setdefault(list(path(x, t))[-1], x)
            for y, j in product(range(1, 25), range(t + 1)):
                self.assertEqual(preimage(y, t, j)[0], starts.get((y, j)))
        self.assertEqual(saved("histories")["controls"]["local"], 482)

    def test_markings(self):
        d = saved("marked")
        self.assertEqual(d["actions"]["sizes"], [[20160, 192], [40320, 192]])
        self.assertEqual(d["actions"]["images"][1][4:6], [99, 105])
        for k, r in d["returns"][0].items():
            self.assertEqual(r, factorial(int(k)) - 1)
        self.assertEqual([r[0] for r in d["returns"][1]], [8, 7])
        for t in d["actions"]["first"].values():
            for i in range(8):
                self.assertEqual(t[d["actions"]["a"][i]], d["actions"]["z"][t[i]])

    def test_cycle_conditions(self):
        from composition.fiftyone.transfer import cycles

        self.assertEqual(json.loads(json.dumps(cycles())), saved("transfer")["cycles"])
        self.assertEqual(
            saved("transfer")["cycles"][1][2], [[[True, False], 12], [[True, True], 6]]
        )

    def test_price(self):
        d = run("triangle", {})
        self.assertEqual(
            (d["rejected"], d["lower"][:2], d["upper"]), (266, (11, 36983), 36995)
        )
        b = saved("banks")
        M = sum(1 << j for j in b["chosen"])
        self.assertTrue(all((M & m).bit_count() >= 3 for _, _, m in b["proof"]))
        self.assertEqual(sum(b["prices"][j] for j in b["chosen"]), d["upper"])

    def test_reader(self):
        from composition.fortyeight.recovery import compatibility

        for h, P, adaptive, forced in saved("protocols"):
            for stop, (maximum, total, T) in enumerate((forced, adaptive)):
                fee = 2 + (len(P) + stop - 1).bit_length()
                leaves = {}
                costs = []
                for x in range(6):
                    if not (32 | h) >> x & 1:
                        continue
                    for err in range(11):
                        node = T
                        history = []
                        while node:
                            p, branches = node
                            self.assertIn(p, P)
                            i = len(history)
                            r = p >> x & 1
                            if err in (2 * i + 1, 2 * i + 2):
                                r = (r + err - 2 * i) % 3
                            history.append(r)
                            node = branches[r]
                        n = len(history)
                        self.assertTrue(n == 5 or (stop and n < 5))
                        costs.append(n * fee + 2 * (n < 5))
                        leaves[tuple(history)] = leaves.get(tuple(history), 0) | (
                            1 << x
                        )
                self.assertEqual([max(costs), sum(costs)], [maximum, total])
                self.assertTrue(
                    all(C[hyp] for C in compatibility(h) for hyp in leaves.values())
                )

    def test_regions(self):
        unit, panels = saved("phase")
        d = saved("regions")
        self.assertEqual(len(panels), 153)
        self.assertEqual(d["unit"], unit)
        for cost, marks, x, y, a, b in d["improving"]:
            _, A, B = next(u for u in panels if u[0] == marks)
            self.assertEqual(cost, abs(x) + abs(y))
            self.assertGreater(a, b)
            for f, z in ((A, a), (B, b)):
                self.assertEqual(
                    z,
                    min(
                        max(
                            c + (i // 4) * x + (i % 4) * y
                            for i, c in enumerate(t)
                            if c >= 0
                        )
                        for t in f
                    ),
                )
        self.assertEqual(d["improving"][-1][1], [[1, 5], [2, 1]])

    def test_clock_bounds(self):
        from composition.fiftyone.clocks import narrow, source

        D = saved("clocks")
        jobs = list(source())
        self.assertEqual(len(jobs), 134)
        for q, (l, r, j) in [(Q(9, 10), D["radius"]), (Q(D["slope"]), D["trial"])]:
            self.assertLessEqual(Q(r) - Q(l), Q(1, 10**15))
            for idx, (_, _, L) in enumerate(jobs):

                def score(h, s, L=L):
                    z = sorted(abs(x + h * (y + s * t)) for x, y, t in L)
                    return z[-5] / z[-1]

                for h in (Q(l), Q(l) / 3):
                    self.assertLess(score(h, q), score(h, 0))
                if idx == j[0]:
                    self.assertGreaterEqual(score(Q(r), q), score(Q(r), 0))
        intervals = [(0, 1)]
        for idx, h, n in D["reject"]:
            self.assertLessEqual(Q(h), Q(D["upper"]))
            W = narrow(jobs[idx][-1], Q(h), Q(1))
            intervals = [
                (max(x, u), min(y, v))
                for x, y in intervals
                for u, v in W
                if max(x, u) < min(y, v)
            ]
            self.assertEqual(len(intervals), n)
        self.assertFalse(intervals)

    def test_disclosure(self):
        d = saved("walsh")
        self.assertEqual(d["impossible"], 165888)
        self.assertEqual(d["bits"], 0)
        self.assertTrue(all([1, 2] in g for g, n in d["attaining"]))
        self.assertEqual(sum(n for g, n in d["attaining"]), 774144)
        self.assertEqual(saved("digits")[-1][-1][-1], [34])
        self.assertEqual(saved("menus")["palette"], {"2": 136, "3": 51, "5": 177})

    def test_jones(self):
        z = saved("jones")
        self.assertEqual(sum(v for m, v in z["masks"]), 6226)
        self.assertEqual(sum(v for m, v in z["masks"] if not m & 3), 2)
        self.assertFalse(z["hits"])
        masks = [m for m, n in z["masks"]]
        possible = [1 << i for i in range(max(masks).bit_length())]
        self.assertFalse(any(all(k & m for m in masks) for k in possible))
        self.assertEqual(
            [
                a | b
                for a, b in combinations(possible, 2)
                if all((a | b) & m for m in masks)
            ],
            [258],
        )

    def test_recurrences(self):
        self.assertEqual(
            Counter(tuple(g[1]) for _, r in saved("rotations") for g in r),
            {(1, 2): 216, (2, 3): 144, (3, 4): 72},
        )
        rows = saved("versions")
        self.assertEqual(len(rows), 134)
        for i, p, k, w in rows:
            self.assertEqual([k[j] for j in p], k)
            self.assertEqual(w, next(t[-1] for t in rows if t[0] == i))

    def test_deadlines(self):
        d = saved("boxes")
        self.assertEqual(d["singletons"], [["expired", 2, 1]])
        self.assertTrue(all(x[-1] for x in d["near"]))
        for _, k, _, rows, free in saved("dispatch"):
            self.assertEqual(k, 245)
            self.assertTrue(free)
            self.assertEqual([v for v, r in rows if not r], [[4, 244, 1]])

    def test_holds(self):
        p = saved("cohorts")["phylo"]
        self.assertEqual(p["counts"], {"3": 3655, "2": 56, "1": 5, "0": 4})
        self.assertEqual(p["held"], [1, {"1": 12}])
        for _, s in saved("rdic"):
            b = s["rows"][s["pick"]][-1]
            self.assertEqual(b, s["base"] - 1)
            self.assertEqual(b, min(t[-1] for t in s["rows"]) + 1)
        for _, n, p in saved("eml"):
            self.assertGreaterEqual(p[0], n)

    def test_endpoints(self):
        for _, r in saved("receipts"):
            self.assertTrue(
                all(u[0] + 1 == v[0] and len(u[1]) == v[0] for _, u, v in r)
            )
        for _, multiplicities, _, marks, records in saved("priority"):
            self.assertEqual(sum(n for _, n in multiplicities), 107485)
            self.assertEqual(len(marks), 2)
            self.assertEqual(
                len({(v, c) for _, v, c in records}), len({c for _, v, c in records})
            )
