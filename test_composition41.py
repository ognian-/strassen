"""Independent checks for Campaign XLI. Uses the archive without sibling checkouts."""

import unittest
from itertools import combinations
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from math import comb
from composition.campaign41 import ARCHIVE, PANELS, render, run
from composition.fortyone.common import get


def data(p):
    return get(p, ARCHIVE)


class Campaign41(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for panel in PANELS:
            self.assertEqual(
                (ARCHIVE / (panel + ".json")).read_text(),
                render(data(panel)) + "\n",
                panel,
            )

    def test_traces(self):
        from composition.thirtyeight.compiler import c, model

        for (_, _, plan), (tag, rows) in zip(
            c.schedules(), data("compiler"), strict=True
        ):
            ops, full, _, uses = model(plan, 0)
            for (cap, budget, bill), (proof, cost, first, path) in zip(
                [(14, 3, 74), (15, 2, 43), (14, 4, 71), (15, 3, 40)], rows, strict=True
            ):
                c.replay(plan, [i for i, m in path])
                left, out = full, first
                paid = total = out.bit_count()

                def live():
                    return sum(
                        x for x, u in uses.items() if x & left == 0 and u & (left | 1)
                    )

                self.assertFalse(out & ~live())
                self.assertLessEqual((live() & ~out).bit_count(), cap)
                for i, m in path:
                    self.assertTrue(left >> i & 1)
                    out &= ~ops[i]
                    self.assertLessEqual((live() & ~out).bit_count(), cap)
                    left ^= 1 << i
                    self.assertFalse(m & ~live())
                    self.assertLessEqual((live() & ~m).bit_count(), cap)
                    total += (m & ~out).bit_count()
                    paid += m.bit_count()
                    out = m
                self.assertEqual((left, total), (0, budget))
                for k, x in enumerate(plan["outputs"], 1):
                    out &= ~(1 << abs(x))
                    need = max(0, len(plan["outputs"]) - k - cap)
                    self.assertGreaterEqual(out.bit_count(), need)
                    while out.bit_count() > need:
                        out &= out - 1
                    paid += out.bit_count()
                self.assertEqual((paid, cost), (bill, bill))

    def test_response(self):
        from composition.fortyone.response import lift, update

        for r in data("response"):
            for c, pi, rows in r["examples"]:
                h = [F(c, 2)] * r["d"]
                p = list(map(F, pi))
                self.assertEqual(list(lift(h)), p)
                for j, q in enumerate(rows):
                    self.assertEqual(
                        list(map(F, q)), [x / sum(update(h, j)) for x in update(h, j)]
                    )
                    self.assertEqual(F(q[j]) - p[j + 1], p[0])
        reg = data("guide")
        self.assertEqual(reg["depth"][-1], [reg["states"] - reg["dead"], {}])
        self.assertEqual(reg["depth"][1][1]["cost"], 15)
        for price, path in reg["paths"]:
            self.assertEqual(price, 1 + sum(max(0, h - 14) for i, h in path))
        self.assertEqual(reg["paths"][-1][0], 65)
        self.assertEqual(data("smooth")["local"]["marked_only"][1], [[1, 26055]])

    def test_asymmetric(self):
        from composition.fortyone.diameter import contains, box, square

        p = data("diameter")
        G, H, t = p["hits"][0]
        for (u, v), x, y, q in [G, H]:
            self.assertEqual(
                (2 * u + 1, 2 * v + 1, 2 + u + v), (x * x, y * y, 10 * q * q)
            )
            self.assertEqual((x - 3 * q) * t[1], (y - 3 * q) * t[0])
        self.assertLess((G[1] - 3 * G[3]) * (H[1] - 3 * H[3]), 0)
        A, B, C, D = map(box, square(4, 4))
        self.assertTrue(
            contains([A, C, box(G[0])], B) and contains([A, C, box(H[0])], D)
        )
        self.assertEqual(
            {(i, j) for i, j, r in p["limits"]},
            {(i, j) for i in range(1, 10) for j in range(1, 10) if i != j or i == 1},
        )
        for a, b, seq in p["limits"]:
            self.assertEqual(len(seq), 3)
            self.assertLess(F(seq[-1][-1]), F(seq[0][-1]))
        # The three exceptional ideal endpoints use interval determinants.
        from composition.killing_pilot import root

        for a, b in [(1, 1), (1, 2), (2, 1)]:
            A, B, C, D = map(box, square(a, b))
            lo, hi = [root(F(1, a + b + 1), up) for up in (False, True)]
            (x, X), (y, Y) = C
            self.assertTrue(
                contains(
                    [A, C, [(x + lo * y, X + hi * Y), (y - hi * X, Y - lo * x)]], B
                )
            )
            self.assertTrue(
                contains(
                    [A, C, [(x - hi * Y, X - lo * y), (y + lo * x, Y + hi * X)]], D
                )
            )

    def test_harmonics(self):
        p = data("harmonics")
        tails = data("bands")
        self.assertEqual(p["total"], comb(36, 9) * (1 + 36 * 4 + 252 * 8 + 378 * 16))
        self.assertEqual(p["control"][-1], 15438)
        self.assertEqual(tails["hist"][8:10], [16012, 81300])
        self.assertEqual(sum(tails["hist"][26:]), 0)
        self.assertEqual(
            [len(g) for r, b, n, g in tails["bands"]], [116, 1948, 678, 36, 0]
        )
        old = set()
        for terms, *_ in get("eighth")["answers"]:
            u = sum(1 << t[0] for t in terms if len(t) == 1)
            old.add((u, *sorted(sum(1 << x for x in t) for t in terms if len(t) == 2)))
        win = []
        for u, a, b, parents, idx in p["answers"]:
            self.assertEqual((u | a | b).bit_count(), 9)
            mask = 0
            bits = u
            while bits:
                v = bits & -bits
                bits -= v
                if (u ^ v, a, b) in old:
                    mask |= v
            self.assertEqual(mask, parents)
            self.assertEqual(mask.bit_count(), 3)
            win.append((u, a, b))
        self.assertEqual(len(set(win)), 76726)
        self.assertEqual(
            sha256(str(sorted(win)).encode()).hexdigest(), data("extend")["digest"]
        )
        self.assertEqual(set(r[-1] for r in p["answers"]), set(range(len(p["graphs"]))))
        from composition.thirtytwo.disclosure import coloring

        for mask in sorted({m for g in p["graphs"] for m in g}):
            E = tuple((a, b) for i, (a, b) in enumerate(p["edges"]) if mask >> i & 1)
            n, clique, colors = coloring(E)
            self.assertLessEqual(n, 13)
            c = dict(colors)
            self.assertTrue(all(c[x] != c[y] for x, y in E))

    def test_readers(self):
        from composition.thirtyseven.readers import packs

        plan = data("readers")["plan"]
        self.assertEqual(len(plan), 83)
        owners = [
            (k, set(v[:-1])) for k, (_, g) in enumerate(packs()["packs"]) for _, v in g
        ]
        seen = set()
        for i, (x, ids, tests) in enumerate(plan):
            current = {j for j, (k, g) in enumerate(owners) if x in g} - seen
            self.assertEqual(set(ids), current)
            seen.update(ids)
            self.assertLessEqual(i + 1 + len(tests), 83)
            self.assertEqual(len(ids) - 1, len(tests))
            for u, y in zip(ids, tests):
                self.assertEqual([j for j, (_, g) in enumerate(owners) if y in g], [u])
        self.assertEqual(sum(len(ids) == 3 for x, ids, t in plan), 14)
        self.assertEqual(run("reader_bound", {}), data("reader_bound"))
        for info, left, r, n, counts in data("joins"):
            self.assertEqual(left, 1)
            self.assertEqual(len(counts), 2)
            self.assertTrue(all(v > 0 for k, v, w in counts))

    def test_assignment(self):
        z = data("joint")
        self.assertEqual(len(z["children"]), 18)
        for strict, trees, extra in z["walls"]:
            self.assertEqual([sum(t[1]) for t in trees], [-15, 0])
            self.assertEqual(trees[0][3], trees[1][3])
            for _, _, g, answers in trees:
                self.assertEqual(len(set(g)), 94)
                self.assertTrue(all(x & y in (0, x, y) for x, y in combinations(g, 2)))
                self.assertEqual(answers, [int(v in g) for v in z["probes"]])
            self.assertEqual(extra, sorted(set(trees[0][2]) ^ set(trees[1][2])))
        self.assertEqual(len(set(z["walls"][0][2]) & set(z["walls"][1][2])), 6)

    def test_fold_and_union(self):
        from composition.forty.fold import simulate

        z = data("fold")
        bad, output = simulate(z["table"], z["initial"], None)
        self.assertFalse(bad)
        self.assertEqual(len(z["changed"]), 16)
        self.assertEqual(len(z["table"]), 233)
        self.assertEqual(set.union(*map(set, z["initial"])), set(range(233)))
        self.assertEqual(len(z["pairs"]), 1)
        result = Counter()
        for collection in data("union"):
            for _, core, cap, arrivals, trials in collection:
                self.assertEqual(sum(arrivals), 610)
                for split, work, best in trials:
                    result[split] += 1
                    if split == 16319:
                        self.assertIsNone(best)
                    else:
                        self.assertEqual(best[0], 0)
                        self.assertLessEqual(sum(len(x) for v, x, ids in best[1]), cap)
        self.assertEqual((sum(result.values()), result[16319]), (96, 32))

    def test_redundant(self):
        for i, (dense, checks, groups) in enumerate(data("jets")):
            self.assertEqual(sum(n for m, q, n, p in groups), 2**26)
            base = groups[0][0]
            from functools import reduce
            from operator import or_

            for m, q, n, p in groups:
                self.assertEqual(m, reduce(or_, q, base))
                self.assertEqual(p[0], 345 if m & 32 else 348)
            for x, roots, four, five, rows in checks:
                self.assertFalse(any(five))
                self.assertEqual(four[0], 3 if i == 0 else 0)
                for m, diff in enumerate(rows):
                    if m & 16:
                        self.assertFalse(any(diff))

    def test_centres(self):
        self.assertFalse(data("wires")["open"])
        for h, masks, axes, cases in data("centres"):
            self.assertEqual(len(cases), 36)
            self.assertEqual(len(axes), 2)
            for _, groups, cap in cases:
                self.assertEqual(sorted(sum(groups, [])), masks)
                self.assertEqual(cap, sum(len(g) for g in groups if len(g) > 1))
                self.assertLessEqual(cap, 3 if h == 15 else 4)

    def test_shared_budget(self):
        from composition.forty.clocks import instances

        group = Counter()
        for (i, j, k, n, offers), (t, u, v, (bank, lines)) in zip(
            data("clocks"), instances(), strict=True
        ):
            self.assertEqual([i, j, k], [t, u, v])

            def score(x, y):
                a = sorted(abs(c + d * x + e * y) for c, d, e in bank)
                return a[-5] / a[-1]

            for x, y, z in offers:
                self.assertEqual(score(F(x), F(y)), F(z))
            self.assertTrue("0" in offers[0][:2])
            if not n:
                group["never"] += 1
                continue
            x, y, r = map(F, offers[1])
            a, b, s = map(F, offers[2])
            self.assertEqual(r, F(offers[0][2]))
            self.assertLess(s, r)
            self.assertLess(score((x + a) / 2, (y + b) / 2), r)
            self.assertLessEqual(x + y, a + b)
            group["positive" if x + y else "zero"] += 1
        self.assertEqual(group, {"never": 88, "positive": 106, "zero": 70})

    def test_cells(self):
        changed = 0
        for p, s, cap, n, cases in data("witness"):
            self.assertEqual(len(cases), 8)
            for fee, k, pieces in cases:
                self.assertEqual(sum(F(v[2]) for v in pieces), 1)
                changed += len({v[0][3] for v in pieces if F(v[2])}) > 1
                for (a, b, c, *_), poly, area, _ in pieces:
                    g = [tuple(map(F, v)) for v in poly]
                    self.assertEqual(
                        F(area),
                        sum(
                            g[i - 1][0] * y - g[i - 1][1] * x
                            for i, (x, y) in enumerate(g)
                        )
                        / 2,
                    )
                    for x, y in g:
                        self.assertEqual(
                            a + b * x + c * y,
                            min(d + e * x + f * y for (d, e, f, *_), *rest in pieces),
                        )
        self.assertEqual(changed, 1551)

    def test_holds(self):
        for edits, plans in data("eml"):
            for _, _, (a, b, ends) in plans:
                self.assertEqual([y - x for x, y in zip(a[:5], b[:5])], [2, 0, 2, 0, 0])
                self.assertEqual([len(x) for start, x in ends], [1, 1])
                self.assertLess(ends[0][-1][-1], ends[1][0])
        for q, common, cost, plan, price, g, d, n in data("codes"):
            self.assertEqual(cost, 140 + common)
            self.assertTrue(all([x, y] == [1, 2] for s, x, y in plan[0]))
            for (_, a), (_, b) in combinations(g, 2):
                self.assertGreaterEqual(sum(u != v for u, v in zip(a, b)), 4)

    def test_limits(self):
        z = data("local")
        self.assertEqual(len(z["old"][1]), 1215)
        self.assertEqual(sum(r[2] for r in z["old"][1]), 1)
        self.assertEqual(z["replayed"], data("delay")["rows"][0]["peaks"])
        for d, (price, n, ends), rows, control in data("cohorts"):
            self.assertEqual(n, len(rows))
            for cost, lens in rows:
                self.assertLessEqual(sum(1 << (d - x) for x in lens), 1 << d)
        z = data("eleventh")["coverage"]
        self.assertEqual(sum(z["rejected"]) + len(z["survivors"]), z["new"])
        self.assertEqual((z["sample"], z["open"]), (17391, 5869038))

    def test_links(self):
        z = data("links")
        for group in z["copies"]:
            for fee, anchor, win, options in group:
                self.assertEqual(win[0], min(q[0] for order, q in options if q))
                self.assertEqual(win[3][0], [19, 26, 20, 24])
        for rows, (_, bad, n, count, first, repairs) in z["graphs"]:
            if bad:
                self.assertEqual(len(repairs), 20)
                self.assertEqual({(x, y) for s, t, x, y in repairs}, {(29056, 0)})
        for trials in z["quads"]:
            paths = [v[2][0][1][2] for v in trials]
            self.assertTrue(all(p == paths[0] for p in paths))

    def test_choices(self):
        z = data("policies")
        self.assertFalse(any(t[-1] for t in z["budgets"]))
        r = z["execution"]["held"]
        self.assertEqual([sum(t[j] for t in r) for j in (1, 4)], [12789598, 15531636])
        for seed, steps, n, results, *_ in data("steering"):
            self.assertLess(results[int(steps == 31)][1], results[int(steps != 31)][1])
        for label, totals in [
            ("held", [50935, 45295, 48998]),
            ("native", [18211, 20703, 24351]),
        ]:
            self.assertEqual(
                [
                    bill.get("index_reads", 0)
                    + bill["validation_coordinates"]
                    + bill.get("sample", 0)
                    for bill, *_ in data("meta")[label][1:4]
                ],
                totals,
            )

    def test_paid_disclosures(self):
        for weight, _, _, cases in data("faces"):
            self.assertEqual(len(cases), 2401)
            gains = [
                max(0, fixed[0] - alt[0]) if alt else 0
                for *_, fixed, alt, gain in cases
            ]
            self.assertEqual(max(gains), 8 if weight == 2 else 6)
        c = [0] * 4
        for row, fee, rent, left, right, joint in data("quotes"):
            self.assertEqual(joint, [a[0] + b[0] for a, b in zip(left, right)])
            self.assertGreaterEqual(min(joint[1:]), joint[0])
            c[rent] += min(joint[1:]) - joint[0]
        self.assertEqual(c, [18, 12, 6, 2])
        r = data("recovery")
        failures = []
        for (z, a), (_, b) in zip(r["one"], r["probe"], strict=True):
            for x, y in zip(sum(a, []), sum(b, [])):
                if x != y:
                    failures.append([z, x, y])
        self.assertEqual(failures, [[z, 999, 7] for z in [26, 27, 30, 31]])

    def test_incidence_prices(self):
        for addr, width, actual, lower, stats, evidence in data("rdic"):
            self.assertEqual(sum(r[3] for r in evidence), actual)
            self.assertEqual(sum(r[4] for r in evidence), lower)
            for where, n, k, price, floor, count, pairs in evidence:
                mask = [0] * 4
                for size, a, b, c in pairs:
                    self.assertEqual(c, [x & y for x, y in zip(a, b)])
                    mask = [x | y for x, y in zip(mask, c)]
                self.assertEqual(floor, sum(x.bit_count() for x in mask))
                self.assertLessEqual(floor, price)
        z = data("transport")
        self.assertEqual(z["total"], sum(n for h, n in z["hist"]))
        self.assertEqual(len(z["supports"]), 24)
        for mask, cost, keys, w in z["supports"]:
            self.assertEqual(mask.bit_count(), 9)
            self.assertEqual([k for k, i in keys], [0, 0, 1, 1])
            self.assertEqual(cost, sum(q.bit_count() for g in w for _, q in g))
            self.assertTrue(all(q & ~mask == 0 for g in w for _, q in g))
        v = data("variations")
        chosen = sum(1 << v["ids"].index(i) for i in v["chosen"])
        self.assertEqual(
            sum(v["cost"][v["ids"].index(i)] for i in v["chosen"]), v["ceiling"]
        )
        self.assertTrue(all((chosen & c).bit_count() >= 3 for c in v["cuts"]))

    def test_shorter_horizon(self):
        cases = sum(data("packing"), [])
        self.assertEqual(len(cases), 982)
        missed = blocked = 0
        for k, i, (x, y), baseline, gate, opt, terminal, paid in cases:
            self.assertEqual((terminal, paid), (opt, opt + 1))
            if x[2] is None and y[2] is None:
                blocked += 1
            elif (x if x[1] == 0 else y)[2] is None:
                missed += 1
        self.assertEqual((blocked, missed), (5, 738))

    def test_purchase(self):
        z = data("fox")
        self.assertEqual(
            {min(F(x[0]) for x in ref) for _, ref, new in z["insured"]}, {F(1, 40)}
        )
        scores = {min(F(x[0]) for x in quotes) for _, quotes in z["positive"]}
        self.assertEqual((len(z["positive"]), len(scores)), (2328, 5))
        z = data("knots")
        for high, total, i, j, w in z["pairs"]:
            bill = [min((z["costs"][str(h)][str(s)], h) for h in (i, j)) for s, u in w]
            self.assertEqual([x for s, x in w], list(map(list, bill)))
            self.assertEqual(
                (high, total), (max(x for x, _ in bill), sum(x for x, _ in bill))
            )
