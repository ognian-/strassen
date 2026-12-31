"""Physical witnesses and independent checks at the observation boundaries."""

import unittest
from fractions import Fraction as Q
from itertools import combinations

from composition.fiftyseven.choicesbase import normalized, past
from composition.sixty import observations_clocks as c
from composition.sixty import observations_deadlines as d
from composition.sixty import observations_faces as f
from composition.sixty import observations_forest as forest
from composition.sixty import observations_lifts as l
from composition.sixty import observations_live as v
from composition.sixty import observations_paths as p
from composition.sixty import observations_spectra as s
from composition.sixty import observations_surface as u


def panel(key):
    return past(60, "observations_" + key)


class Observations(unittest.TestCase):
    def test_clocks(self):
        D = panel("clocks")
        games = c.old()
        savings = [0, 0]
        self.assertEqual(len(D["records"]), 37)
        for i, k, rows in D["records"]:
            self.assertEqual(k, games[i]["case"])
            for index, item in enumerate(rows):
                law = games[i]["hidden" if index < 2 else "told"][index % 2]
                maxima = item["maximal"]
                self.assertEqual(c.maxima(law), maxima)
                n = len(maxima)
                if index < 2 and n > 1:
                    savings[index] += int(
                        (n - 1).bit_length() > (item["late"][1][1] - 1).bit_length()
                    )
                if index >= 2:
                    self.assertTrue(all(b == n for a, b, *_ in item["late"]))
                for b, m, groups, bm, blind in item["late"]:
                    self.assertLessEqual(m, bm)
                    self.assertEqual((m, bm), (len(groups), len(blind)))
                    for parts in (groups, blind):
                        self.assertEqual(
                            (sum(parts), sum(z.bit_count() for z in parts)),
                            ((1 << n) - 1, n),
                        )
                    self.assertTrue(all(z.bit_count() <= b for z in blind))
                for names, b, track in item.get("trail", []):
                    E = c.unions(maxima)
                    for z, tight in track:
                        for cls, addr, mask, groups in tight:
                            self.assertEqual(sum(groups), names)
                            self.assertLessEqual(len(groups), b)
                            for group in groups:
                                h = E[group]
                                bit = (h >> (1 + cls) & 1) | (
                                    (h >> (3 + 4 * cls) & 15) << 1
                                )
                                self.assertFalse(mask >> bit & 1)
        self.assertEqual(savings, [13, 12])
        self.assertEqual(
            [(b, m, h) for b, m, _, h, _ in D["records"][0][2][0]["late"][:5]],
            [(1, 11, 11), (2, 6, 7), (3, 4, 5), (4, 4, 5), (5, 4, 4)],
        )
        w = D["records"][7][2][0]
        self.assertEqual(set(w["maximal"]), {2047 ^ (1 << j) for j in (5, 6, 8, 9, 10)})
        self.assertEqual([x[1] for x in w["late"]], [5, 3, 2, 2, 2])

    def test_deadlines(self):
        a = panel("deadlines")
        self.assertEqual(sum(n for k, x, y, n in a["counts"]), 660)
        for m, (word, marks) in a["tight"]:
            D = tuple((2 * i, -1, 2 * i) for i in range(1, m + 1)) + (
                (-1, 2 * m, 2 * m),
            ) * (2 * m + 1)
            self.assertTrue(d.verify(D, 2 * m, word))
            self.assertIsNone(d.calendar(D, 2 * m, False))
            self.assertGreaterEqual(len(marks), m - 1)
        for m, (word, marks) in a["width"]:
            D = tuple(
                x
                for i in range(m)
                for x in ((2 * m + 1, i or -1, m - i), (i or -1, 2 * m + 1, m - i))
            )
            self.assertTrue(d.verify(D, 2 * m + 1, word))
            self.assertFalse(marks)
            self.assertTrue(
                all(
                    any(x < y for x, y in zip(a, b, strict=True))
                    and any(x > y for x, y in zip(a, b, strict=True))
                    for a, b in combinations(D, 2)
                )
            )
        self.assertEqual(
            [[w[0] is not None for w in rows] for k, rows in a["control"]],
            [[False, False], [False, True], [False, True], [True, True]],
        )

    def test_lifts(self):
        a = panel("lifts")
        self.assertEqual(normalized(l.double(16)), a["joint"])
        self.assertEqual(a["joint"]["degrees"][:2], [29, 29])
        self.assertEqual(len(a["rotated"]), 32)
        self.assertEqual(a["single"][1]["degrees"][0], 21)
        for r in [*a["single"], a["joint"], a["full"]]:
            x = [tuple(u) for c in r["cells"] for u in c]
            self.assertTrue(all(r["cells"]))
            self.assertEqual(len(x), len(set(x)))
            self.assertEqual(len(x) - len(r["cells"]), r["extra"])
            self.assertEqual(len(x) + r["empty"], r["n"] * (r["n"] - 1) // 2)

    def test_harmonics(self):
        H = panel("spectra")
        T = H["threshold"]
        self.assertEqual(T["flats"], [[242, 9845], [22, 16]])
        self.assertEqual(len(T["lifts"]), 55)
        base = s.transfers()["01022313324"][7]
        h = s.signvec(base, 0, 64)
        edges = []
        fees = []
        for U, m, count, bids in T["lifts"]:
            for a in range(6):
                pairs = [x for x in U if not (x >> a & 1) and x ^ (1 << a) in U]
                if len(pairs) == 2:
                    self.assertTrue(all(h[i] == h[i ^ (1 << a)] for i in pairs))
                    edges.append(U)
            for pair, g, rew in bids:
                for j, perm in [(0, g), (7, rew)]:
                    v = s.signvec(base, j, 64)
                    v = v + [-x for x in v]
                    self.assertEqual(sorted(perm), list(range(128)))
                    self.assertEqual(list(s.directed(perm)), pair)
                    self.assertEqual(s.support([v[i] for i in perm]), m)
                fees.append(pair)
        self.assertEqual(edges, [[4, 6, 13, 37, 39]])
        self.assertEqual(fees, [[992, 274], [992, 270], [992, 270]])
        maps = H["exchange"]["variants"]
        self.assertEqual([x["drops"] for x in maps], [130, 116])
        for x in maps:
            self.assertEqual(normalized(s.audit(x["g"])), x)
        self.assertEqual(
            [
                next(b for i, j, z, b in x["before_after"] if (i, j) == (4, 13))
                for x in maps
            ],
            [57, 56],
        )

    def test_fees(self):
        X = panel("faces")
        self.assertEqual(X["exclusions"], [["unsat", "unsat"]] * 5)
        self.assertEqual(
            X["new"],
            [["2/5", "1/2"], ["11/10", "13/10"], ["7/5", "29/20"], ["17/10", "inf"]],
        )
        self.assertEqual([len(x) for x in X["third"]], [4, 4, 3, 2])
        self.assertEqual([len(x) for x in X["ten"]], [2, 3])
        for i, k, a, b, z, t in [
            (
                0,
                5,
                Q(97, 32),
                Q(1, 32),
                Q(363, 64),
                [["91/64", "93/64"], ["95/64", "inf"]],
            ),
            (1, 9, Q(24), Q(3), Q(59), [["29/4", "10"], ["11", "inf"]]),
        ]:
            self.assertEqual(
                f.intervals(X["first"][i][0], a, b, [(k + 1, 0), (2, z)]), t
            )
        for rule, A in X["caps"].items():
            self.assertEqual(normalized(f.caps(rule)), A)
            self.assertTrue(all(not z or z[0] <= 3 for a, b, n, z in A))

    def test_paths(self):
        lifts = panel("halves")
        self.assertEqual(lifts["seven"], [[1, 4, False, 28], [4, 1, True, 7]])
        for m, num, examples in lifts["long"]:
            r = 2 ** (m - 1) - 1
            self.assertEqual(num, r * (r - 1))
            self.assertEqual([a for a, n, t, b in examples], [2**r] * 2)
            self.assertEqual([t for a, n, t, b in examples], [1, r + 1])
        bank = panel("paths")
        self.assertEqual(bank["through_eight"][-1], [8, 6435, 35])
        self.assertEqual(sum(y[-1] for y in bank["matching"]), 7)
        for a, b, x, y, yes in bank["matching"]:
            for R, V in [(a, x), (b, y)]:
                self.assertTrue(
                    all((u ^ v).bit_count() == 1 for u, v in zip(R, V, strict=True))
                )
                self.assertEqual(
                    set.union(*(p.ball(7, j) for j in R + V)),
                    set.union(*(p.ball(7, j) for j in R)),
                )
                self.assertEqual(
                    len(set.union(*(p.ball(7, j) for j in V))), 64 if yes else 40
                )
        U = panel("surface")
        self.assertEqual(U["caps"], [1, 2, 8, 14, 29, 44, 64])
        self.assertEqual(U["old_and_new"], [150, 120])
        self.assertEqual(normalized(u.deploy()), U["audit"])

    def test_forest(self):
        a = panel("forest")
        self.assertEqual(normalized(forest.crossing()), a["new_swap"])
        self.assertEqual(normalized(forest.dual()), a["dual"])
        self.assertEqual(sum(t[-1] for t in a["dual"]), 121)
        # Exact Gaussian elimination of the archived covariance.
        C = [
            list(map(Q, row)) + [Q(i == j) for j in range(6)]
            for i, row in enumerate(a["new_swap"]["C"])
        ]
        for i in range(6):
            self.assertGreater(C[i][i], 0)
            C[i] = [x / C[i][i] for x in C[i]]
            for j in range(6):
                if j != i:
                    C[j] = [x - C[j][i] * y for x, y in zip(C[j], C[i], strict=True)]
        self.assertEqual(
            [(i, j) for i, j in combinations(range(6), 2) if C[i][j + 6]],
            [(0, 5), (1, 4), (2, 4), (3, 4)],
        )
        self.assertTrue(all(C[i][j + 6] <= 0 for i, j in combinations(range(6), 2)))
        for k in (4, 5):
            for m, N in [(2, 105), (3, 15)]:
                self.assertEqual(
                    sum(n for t, g, n, b, e in a["cases"] if t == k and len(g) == m), N
                )
        self.assertEqual(
            next(
                e[0]
                for t, g, n, b, e in a["cases"]
                if t == 4 and len(g) == 3 and n == 3
            ),
            {"joint": 298, "dual4": 32, "dual5": 14},
        )

    def test_live(self):
        R = panel("live")
        self.assertEqual(normalized(v.run()), R)
        self.assertEqual(sum(R["marked"].values()), 35805)
        for r, g in zip(R["sites"], [105, 87], strict=True):
            self.assertEqual([z[0] for z in r["lifted"]], [g, g])
            self.assertTrue(all(x == y == 0 for H, k, x, y in r["groups"]))
