"""Replay campaign XXXII certificates from the archive without sibling checkouts."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import isqrt

from composition.campaign32 import ARCHIVE, PANELS, render, run
from composition.thirtytwo import fold, knots, marks, net, rays, routes
from composition.thirtytwo.attachments import bound, held, spine
from composition.thirtytwo.common import prev


def data(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


class Campaign32(unittest.TestCase):
    def test_inventory(self):
        names = {p.stem for p in ARCHIVE.glob("*.json")}
        self.assertEqual(len(PANELS), len(names))
        self.assertEqual(set(PANELS), names)
        for k in names:
            self.assertEqual(
                (ARCHIVE / (k + ".json")).read_text(), render(data(k)) + "\n", k
            )

    def test_dispatch(self):
        a = data("fold")
        ref = prev("disclosure")["dispatch"]["lower"]
        for x, y, n, gs, route, states in a["literal"]:
            self.assertEqual(n, ref[y])
            self.assertEqual({j for g in gs for j in g}, set(range(512)))
            self.assertEqual(fold.replay(x, y, gs, route), states)
        self.assertEqual(
            {(k, c) for _, n, k, c, *_ in a["prices"] if n == 9}, {(463, 4579)}
        )
        pairs = {(x, y): (v, w) for x, y, v, s, w in a["fold"]}
        self.assertEqual(len(pairs), 72)
        self.assertEqual(
            [(x, y) for (x, y), (lo, hi) in pairs.items() if hi < pairs[y, x][0]],
            [(1, 256), (8, 128), (32, 2)],
        )
        for (x, y), (lo, hi) in pairs.items():
            self.assertEqual(fold.build(x, y)[2], hi)
            self.assertLessEqual(lo, hi)

    def test_frontiers(self):
        for r in data("digits"):
            self.assertEqual(
                [[(q, v[0]) for q, v in z] for z in r["fronts"]],
                [[(q, v[0]) for q, v in z] for z in r["lower"]],
            )
            self.assertEqual([v[0] for _, v in r["fronts"][1]], [72, 69, 68, 67])
        t = data("transport")
        self.assertEqual(
            [sum(r["front"][j][k] for _, r in t) for j in [0, -1] for k in [0, 1]],
            [53, 341, 62, 268],
        )
        for _, r in t:
            for n, p, family, seq in r["front"]:
                m = 0
                for h, a, b in seq:
                    self.assertFalse(m & h)
                    m |= h
                    self.assertTrue(a and b and a != b)
                self.assertEqual(
                    sum(family), sum(1 + j % 3 for j in range(m.bit_length()))
                )
        for t in data("dictionary"):
            self.assertEqual(len({r[0] for r in t[3:]}), 1)

    def test_mark_trees(self):
        _, games = marks.m.prepare()
        for i, d, f, u, v, steps in data("marks"):
            self.assertLess(u, v)
            self.assertEqual(len(steps), f + 2)
            for rent, (q, w) in enumerate(steps, -1):
                self.assertEqual(q, v)
                self.assertEqual(marks.replay(games[i], d, f, w, 2, rent), q)

    def test_packing_bound(self):
        a = data("packing")
        r = a["proof"]
        _, word, x, y = r["target"]
        seen = 0
        for (_, v, b, c), s in zip(r["rivals"], r["supports"], strict=True):
            self.assertEqual(v ^ word, s)
            self.assertTrue(s)
            self.assertFalse(seen & s or x & b or y & c)
            seen |= s
        self.assertEqual(len(r["supports"]), 4)
        self.assertEqual(len(a["rows"]) + a["free"], 1890)
        self.assertEqual(sum(x != y for _, x, y, z in a["rows"]), 25)
        for i in [1, 2, 3]:
            self.assertEqual(
                list(map(max, zip(*(r[i] for r in a["rows"])))), [17, 16, 15]
            )

    def test_combs(self):
        total = ties = positive = 0
        for branch in data("contexts").values():
            for case in branch:
                for i, j, lo, hi, first, second in case["pairs"]:
                    total += 1
                    self.assertEqual(bool(second), bool(lo or hi))
                    positive += bool(second)
                    ties += bool(second and not first)
                    for menu in [case["selected"], case["blind"]["separators"]]:
                        self.assertEqual(
                            any(v[i] != v[j] for x, y, e, v in menu), bool(second)
                        )
                        self.assertTrue(
                            all(lo <= v[i] - v[j] <= hi for x, y, e, v in menu)
                        )
        self.assertEqual((total, positive, ties), (505, 330, 25))

    def test_stem_moments(self):
        # Reconstruct the second moment and both marginals with integer weights.
        named = data("named")["named"]
        self.assertEqual(len(named), 2)
        for trial, prices, clades in named:
            self.assertEqual(len(set(clades)), 94)
            self.assertEqual(max(clades).bit_count(), 95)
            for x, y in combinations(clades, 2):
                self.assertIn(x & y, (0, x, y))
        for mode, panels in data("stems").items():
            for r in panels:
                self.assertTrue(r["halfspaces"]["triangle"])
                N = r["mass"]
                m = {i: dict(t) for i, t in r["marginals"]}
                self.assertTrue(all(sum(w.values()) == N for w in m.values()))
                if r["box"] != 125:
                    self.assertEqual(sum(bool(v[-2]) for v in r["rows"]), 149)
                    continue
                pairs = {tuple(ij): t for ij, t in r["joints"]}
                self.assertEqual(len(pairs), 45)
                for ij, t in pairs.items():
                    for j, i in enumerate(ij):
                        col = Counter()
                        for v, w in t:
                            col[v[j]] += w
                        self.assertEqual(col, m[i])
                sub = {1, 3, 5, 7, 8, 11, 12, 18}
                for i, j, d, terms, p, q in r["rows"]:
                    g = {s: dict(h) for s, h in terms}
                    delta = sum(w * g[s][x] for s in g for x, w in m[s].items())
                    square = sum(w * g[s][x] ** 2 for s in g for x, w in m[s].items())
                    mixed = sum(
                        w * g[s][x] * g[t][y]
                        for s, t in combinations(g, 2)
                        for (x, y), w in pairs[s, t]
                    )
                    self.assertEqual(p, N * d + delta)
                    self.assertEqual(q, N * d * d + 2 * d * delta + square + 2 * mixed)
                    self.assertEqual(
                        bool(q), any(v[i - 1] != v[j - 1] for _, v, _ in named)
                    )
                    if {i, j} <= sub:
                        self.assertGreater(q, 0)
                        for f in (min, max):
                            self.assertLessEqual(
                                abs(d + sum(f(z.values()) for z in g.values())), 6
                            )
                self.assertEqual(sum(bool(v[-1]) for v in r["rows"]), 146)

    def test_interfaces(self):
        cuts = data("interfaces")["cuts"]
        for r in cuts:
            z = r["matrix"]
            self.assertEqual(len(set(map(tuple, z))), 2)
            self.assertEqual(
                sum(
                    a * b
                    for i, a in enumerate(r["inside"])
                    for j, b in enumerate(r["outside"])
                    if not z[i][j]
                ),
                r["count"],
            )
            for i, j, a, b in r["directed"]:
                self.assertEqual(not (a or b), z[i] == z[j])
        self.assertEqual(cuts[0]["count"], cuts[1]["count"])
        d = data("display")
        self.assertEqual(d["controls"], 96)
        self.assertTrue(all(r["states"] <= r["old"] for r in d["panels"].values()))
        p = d["panels"]["optimized"]
        self.assertEqual(
            [p[k] for k in ("old", "states", "gates", "support")],
            [26623, 13582, 86362, 8545],
        )
        t = data("temporal")
        self.assertEqual((t["orders"], t["nonzero"]), (30948, 132))
        for mode in ("price", "direct", "degree", "cycles", "both", "shuffle"):
            rows = [r for r in t["rows"] if r[4] == mode]
            self.assertEqual(len({r[1] for r in rows}), 105)
            self.assertEqual(
                sum(r[8] - r[9] for r in rows), 12 if mode == "price" else 13
            )
            self.assertTrue(all(r[13] == 22 for r in rows))

    def test_two_deviations(self):
        a = data("attachments")
        self.assertEqual(a["scan"]["front"], [[40, 82, 796, 213, 551]])
        for d, L, rows, seq in a["scan"]["witness"]:
            for x, v, e in rows:
                t = spine(x)
                self.assertEqual((list(t)[11], t[v], t[1]), (v, d, L + d))
                self.assertLessEqual(len(e), 2)
            self.assertEqual(
                seq, [len(set(x)) for x in held([v for x, v, e in rows], L)]
            )
        for m, h, w in a["bounds"]:
            self.assertEqual(render(bound(m)), render([m, h, w]))
        test = a["forecast"]
        seen = {v for r in prev("attachments")["forecast"]["rows"] for v in r[2]}
        for L, d, vals, _, _, rank, _, _, keys in test["rows"]:
            self.assertEqual(rank, len(set(held(vals, 34)[34])))
            for v, (x, e) in zip(vals, keys, strict=True):
                self.assertNotIn(v, seen)
                seen.add(v)
                t = spine(x)
                self.assertEqual((list(t)[12], t[v], t[1]), (v, d, d + L))
                self.assertLessEqual(len(e), 2)
        self.assertEqual(
            [sum(z for i, k, n, z, log in test["fits"] if i == j) for j in range(6)],
            [11049, 11477, 10835, 11133, 11314, 11672],
        )

    def test_orders(self):
        for name in ("peak", "deadlines"):
            self.assertEqual(render(run(name, {})), render(data(name)))
        peak = data("peak")
        self.assertEqual(Counter(r[2] for r in peak), {17: 144})
        d = data("deadlines")
        best = {tuple(x): min(y[2] for y in d if y[1] == x) for _, x, *_ in d}
        self.assertEqual(
            Counter(v for x, v in best.items() if len(x) == 3), {17: 3, 18: 12, 19: 1}
        )
        for h, b in best.items():
            if len(h) == 3:
                self.assertEqual(b, max(best[g] for g in combinations(h, 2)))
        for x, v in best.items():
            for y in combinations(x, len(x) - 1):
                if y:
                    self.assertLessEqual(best[y], v)
        for q, slack in zip(data("walsh"), [3, 4], strict=True):
            self.assertEqual(q["orders"], sum(r[1] for r in q["rows"]))
            self.assertEqual(
                min(max(a - b for a, b in zip(r[0], q["first"])) for r in q["rows"]),
                slack,
            )
            self.assertTrue(all(r[-1] == 22 for r in q["rows"]))

    def test_matrix(self):
        for n, size, count, num in [("coupled", 37, 14936, 4), ("third", 4, 1330, 0)]:
            v = data(n)
            self.assertEqual(len(v), size)
            self.assertEqual(sum(len(x[-1]) for x in v), count)
            self.assertEqual(sum(t[3] == -1 for x in v for t in x[-1]), num)
        self.assertEqual(render(run("third", {})), render(data("third")))
        a = data("fourth")
        v = a["coverage"]
        self.assertEqual(v["new"], sum(v["rejected"]) + len(v["survivors"]))
        self.assertEqual(v["sample"], 7762 + len(v["survivors"]))
        self.assertEqual(v["open"], 5906166 - sum(v["rejected"]))
        self.assertEqual(
            (a["starts"], a["sizes"], a["hits"], a["small"]),
            (1576, {"11": 2400}, [], []),
        )

    def test_fox(self):
        outcomes = data("rays")
        panel = data("net")
        self.assertEqual(len(panel["supports"]), 48)
        self.assertEqual(len(panel["rejected"]), 150)
        for p in (1000003, 1000033):
            self.assertTrue(all(p % i for i in range(2, isqrt(p) + 1)))
        self.assertEqual(
            Counter(t[1] for t in outcomes["designs"]), {True: 44, False: 8}
        )
        for row, d in zip(panel["proofs"], outcomes["designs"], strict=True):
            self.assertEqual(row["rows"], d[0])
            bank = net.f.bank() + net.extra(d[0])
            if not d[1]:
                _, _, indices, pair = d
                x, y, u, v, q = rays.split(*pair)
                self.assertGreater(min(x + y + u + v), 0)
                self.assertLessEqual(len(indices), 4)
                self.assertEqual(
                    indices, [j for j, r in enumerate(bank) if net.f.x.x.dot(r, q)]
                )
                continue
            hist, exc = d[2:] if row["open"] else (row["hist"], row["left"])
            self.assertEqual(sum(n for _, n in hist), 7315)
            self.assertEqual(len(exc), sum(n for v, n in hist if min(v) < 21))
            for cut, r, q, _ in exc:
                self.assertTrue(
                    all(
                        not net.f.x.x.dot(b, q)
                        for j, b in enumerate(bank)
                        if j not in cut
                    )
                )
        a = data("clocks")
        self.assertEqual(Counter(q[0] for q in a["thresholds"]), {"1/15": 44})
        for _, _, lo, hi in a["segments"]:
            for t in (lo, hi):
                self.assertEqual(Fraction(t[0]), max(map(Fraction, t[2:])))

    def test_decoding(self):
        self.assertEqual(render(run("optics", {})), render(data("optics")))
        a = data("optics")["optical"]
        self.assertEqual(len(a["adaptive"]), 114)
        self.assertTrue(all(r[1] is not None for r in a["adaptive"]))
        self.assertEqual(a["hist"][-1][0], 42)
        k = data("knots")
        policies = data("policies_check")
        self.assertEqual(len(policies), sum(t[1] == 14 for t in k["words"]["rows"]))
        for p in policies:
            self.assertEqual(sum(map(len, p["prefix"])) + p["bills"][-1][0], 14)
        z = k["cycles"]
        self.assertEqual(len({j for e in z["match"] for j in e}), 2 * 438)
        self.assertEqual(z["bound"] + len(z["match"]), 11894)
        self.assertEqual(
            len(knots.matching(1 + max(map(max, z["edges"])), z["edges"])), 438
        )
        for q, (m, _, b, seq) in enumerate(data("disclosure")["variable"], 2):
            self.assertEqual(sum(c for c, w in seq), b)
            for c, w in seq:
                self.assertLess(max(w), q)
                self.assertEqual(sum(1 + x + abs(x - y) for x, y in zip(w, [0, *w])), c)
                self.assertLessEqual(c, m)
            for (_, v), (_, w) in combinations(seq, 2):
                self.assertGreaterEqual(sum(x != y for x, y in zip(v, w)), 3)

    def test_deletion(self):
        for i, j, k in [(0, 0, 5), (1, 2, 3)]:
            a, b = [routes.p.old.catalog()[i, 2][r] for r in (j, k)]
            self.assertEqual(a["labels"], b["labels"])
            self.assertFalse(set(a["goals"]) & set(b["goals"]))
        for tag, i, n, count, r in data("routes")["exchange"]:
            u, v = r[-1]
            self.assertEqual(u[-1][: n + 1], v[-1][: n + 1])
            self.assertEqual(r[0], max(u[0], v[0]))
        for z in data("union"):
            self.assertEqual(z["control"], 6900)
            self.assertEqual(
                Counter(sum(lo.values()) - cap for region, cap, lo, w in z["records"]),
                {1: 4481, 0: 97},
            )
            self.assertFalse(any(row[-1] for row in z["records"]))
        for z in data("rdic"):
            for key, idx, blocks, records in z["triangles"]:
                self.assertEqual(
                    [
                        sum(1 << j for j, v in enumerate(blocks) if v[r] >> a & 1)
                        for r, a in records
                    ],
                    [3, 5, 6],
                )
        self.assertEqual(
            [len(a["clauses"]) for a in data("angles")], [126, 134, 227, 261]
        )
        for a in data("angles"):
            self.assertTrue(all(t[-1] == 1 for t, c in a["tally"] if t[2] == 3))

    def test_other_prices(self):
        s = data("sensors")
        self.assertEqual(sum(r[4] > r[5][0] for r in s["damaged"]), 224)
        self.assertEqual(max(r[5][0] for r in s["damaged"]), 8)
        self.assertEqual([v[2] for v in s["jets"]], [6, 119, 6, 119])
        for _, _, _, _, rows in s["jets"]:
            for key, sub, x, pair in rows:
                self.assertEqual(len({str(r[2]) for r in sub}), 1)
        for n in ("eml", "ranks", "variations"):
            self.assertEqual(render(run(n, {})), render(data(n)))
        for _, v in data("eml"):
            self.assertEqual(
                [min(g for t, s, g, p, e in v if p <= k) for k in (36, 37)],
                [v[0][2] - 1125, v[3][2] - 1125],
            )
        self.assertTrue(all(r[1][0] == r[2][0] for r in data("rotations")))
        self.assertEqual(sum(v[0] < h for h, c, n, v, w in data("returns")), 4)
        self.assertEqual(sum(r[1] for r in data("returns")), 5259)
        self.assertEqual(len(data("stock")["failures"]), 48)
        self.assertTrue(all(t[1][1] == t[1][2] for r in data("versions") for t in r[3]))
        self.assertTrue(
            all(not (r["unresolved"] or r["counts"]) for r in data("jones")["results"])
        )
        for fee, mode, q, t, stay, base, control, *_ in data("policies")["execution"][
            "results"
        ]:
            self.assertEqual(t, control)
            self.assertLess(sum(t), sum(stay))
        self.assertEqual(
            [k for k, q, t, r, go, g in data("policies")["traversal"] if go], [4] * 3
        )

    def test_controller_controls(self):
        a = data("steering")
        for group, counts in [
            ("late/all", [2, 0, 2]),
            ("late/fixed", [558, 1048, 522]),
            ("column/new/fixed", [14, 35, 16]),
            ("row/new/fixed", [12, 84, 12]),
        ]:
            r = a["front"][group]
            self.assertEqual(
                [x["misses"] for x in [*r["controls"], r["trained"]["counts"]]], counts
            )
        self.assertEqual(
            sum(r[3]["counts"]["menus"] for r in a["actual"] if r[1] == 2), 144
        )
        self.assertFalse(any(r[3]["counts"]["misses"] for r in a["actual"]))
        for _, id, q, p, go, rows in data("policies")["traversal"]:
            if not go:
                continue
            self.assertEqual(len({s for s, *_ in rows}), 4)
            self.assertTrue(all(any(z[1] for z in g) for g in (q, p)))
            for s, x, y in rows:
                self.assertEqual(x[1] + y[1], 1)
                g = (x if x[1] else y)[2]
                self.assertGreater(g[-1], 0)
                self.assertGreaterEqual(min(g), 0)

    def test_observation_budgets(self):
        d = data("disclosure")
        for a, b, n, best, early in d["faces"]:
            self.assertEqual(best[0], early)
            self.assertEqual(early, 15 - n)
        self.assertEqual([r[-1][0] for r in d["harmonics"][:1]], [14])
        self.assertEqual(min(map(max, zip(*(r[1] for r in d["harmonics"][1:])))), 14)
        for a, b, j, x, y in d["laws"]:
            self.assertEqual(x[:2], y[:2])
            self.assertEqual(x[:2], [6871, 20613])
        for _, p, opts, one, two in data("travel"):
            self.assertIn(p + one[0], (89, 549))
            self.assertEqual(one[0], two[0])
            self.assertGreater(one[1], two[1])
        self.assertEqual(
            Counter(min(r[2] for r in v if r[3] == 36) for e, v in data("eml")),
            {2480: 4, 2554: 8, 2628: 12},
        )

    def test_names_and_repeated_edges(self):
        from composition.thirtytwo.temporal import decorate

        edges = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]

        def menu(order):
            return {k: dict(quote=0 if j % 5 < 4 else 1) for j, k in enumerate(order)}

        m = menu(edges)
        n = menu([(23 - i, 23 - j) for i, j in edges])
        dup = menu(edges + [(1, 0)])
        decorate(m)
        decorate(n)
        decorate(dup)
        for i, j in edges:
            for z in ("cycles", "degree", "both"):
                self.assertEqual(m[i, j][z], n[23 - i, 23 - j][z])
                self.assertEqual(m[i, j][z], dup[i, j][z])
