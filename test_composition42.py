"""Independent checks for Campaign XLII. Uses the archive without sibling checkouts."""

import unittest
from itertools import combinations
from fractions import Fraction as F
from composition.campaign42 import ARCHIVE, PANELS, render, run
from composition.fortytwo.common import get


def data(p):
    return get(p, ARCHIVE)


class Campaign42(unittest.TestCase):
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

        held = data("held")
        plans = [
            (p, r)
            for (_, _, p), (_, r) in zip(c.schedules(), data("compiler"), strict=True)
        ]
        self.assertEqual(len(plans), 144)
        plans.append((held["plan"], held["records"]))
        for number, (plan, rows) in enumerate(plans):
            ops, full, _, uses = model(plan, 0)
            targets = (
                [62, 60, 59, 58, 31, 29, 28, 27]
                if number == 144
                else [69, 67, 66, 65, 38, 36, 35, 34]
            )
            for j, (bill, (proof, cost, first, path)) in enumerate(
                zip(targets, rows, strict=True)
            ):
                cap = 14 + j // 4
                self.assertEqual(proof[:2], [cap, 2 + j % 4])
                self.assertEqual(proof[3], targets[4 * (j // 4) + 3])
                budget = 17 - cap + proof[1]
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
                    self.assertLessEqual(live().bit_count(), 17)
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

    def test_readers(self):
        from composition.thirtyseven.readers import packs

        plan = data("readers")["plan"]
        self.assertEqual(len(plan), 84)
        owners = [
            (k, set(v[:-1])) for k, (_, g) in enumerate(packs()["packs"]) for _, v in g
        ]
        seen = set()
        for i, (x, ids, tests) in enumerate(plan):
            current = {j for j, (k, g) in enumerate(owners) if x in g} - seen
            self.assertEqual(set(ids), current)
            seen.update(ids)
            self.assertLessEqual(i + 1 + len(tests), 84)
            self.assertEqual(len(ids) - 1, len(tests))
            for u, y in zip(ids, tests):
                self.assertEqual([j for j, (_, g) in enumerate(owners) if y in g], [u])
        self.assertEqual(sum(len(ids) == 3 for x, ids, t in plan), 12)
        self.assertEqual(run("reader_bound", {}), data("reader_bound"))
        for info, left, r, n, counts in data("joins"):
            self.assertEqual(left, 1)
            self.assertIn(len(counts), [2, 3])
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

        self.assertEqual(z["plan"][1:], get("readers")["plan"])
        self.assertIn(z["plan"][0][0], z["shared"])
        h = data("pins")
        self.assertEqual(len(h["trees"]), 5)
        self.assertEqual(
            len(
                {tuple(x in tree for x in h["questions"]) for _, tree, _ in h["trees"]}
            ),
            5,
        )
        self.assertEqual(len(h["questions"]), 3)

    def test_parity_obstruction(self):
        from composition.twentyfive.transport import solve

        A, B = data("parity")["equations"]
        self.assertEqual([len(A), len(B)], [2, 3])
        self.assertTrue(all(solve(q) for q in A + B))
        self.assertTrue(all(solve(x + y) is None for x in A for y in B))
        self.assertFalse(data("transport")["supports"])

    def test_algebra(self):
        for weight, hist, left in data("wires"):
            self.assertEqual(sum(r[1] for r in hist), 385)
            self.assertEqual(len(left), 4 if weight == 3 else 0)
        for P, bad, rows in data("blocks"):
            self.assertFalse(bad)
            self.assertEqual(sorted(sum(P, [])), list(range(8)))
            self.assertEqual([t[-1] for t in rows], [None] + [[]] * 7)
        try:
            import sympy
        except ImportError:
            return
        self.assertTrue(sympy)
        for name in ["wires", "blocks"]:
            self.assertEqual(render(run(name, {})), render(data(name)))

    def test_deletions(self):
        h = data("harmonics")
        self.assertEqual([r[0] for r in h["widths"]], get("bands")["hist"])
        self.assertEqual(sum(r[1] for r in h["widths"]), 16318464)
        for d, (total, won, gap, unreached, lo, hi) in enumerate(h["widths"]):
            self.assertLessEqual(won, total)
            self.assertEqual(gap + unreached, 0)
            if won:
                self.assertEqual((lo, hi), (d - 6, d - 6))
        roots = {tuple(q) for q in get("bands")["bands"][0][-1]}
        self.assertEqual(len(h["largest"]), 36)
        for m, a, b, r in h["largest"]:
            self.assertIn((r, a, b), roots)
            self.assertEqual(r & ~m, 0)
            self.assertEqual((m ^ r).bit_count(), 18)

    def test_codes(self):
        for q, common, cases in data("codes"):
            self.assertTrue(all(r[3] == 999 for r in cases[:-1]))
            cap, _, _, charge, words, checks = cases[-1]
            self.assertEqual(cap, 18 + common)
            self.assertEqual(len(words), 9)
            if common:
                self.assertEqual(len(set(map(len, words))), 1)
            bills = []
            for w in words:
                seq = list(map(int, w))
                self.assertLess(max(seq), q)
                bills.append(
                    len(seq)
                    + sum(seq)
                    + sum(abs(a - b) for a, b in zip([0] + seq, seq + [0]))
                )
            self.assertEqual(sum(bills), charge)
            self.assertEqual(max(bills), cap)
            self.assertTrue(
                all(
                    sum(i != j for i, j in zip(x, y)) >= 5
                    for x, y in combinations(words, 2)
                )
            )
            self.assertTrue(all(t[2] >= 3 for t in checks))

    def test_squares(self):
        from composition.fortyone.diameter import box, contains

        self.assertEqual(sum(t[-1] for t in data("clocks")), 0)
        self.assertEqual(sum(t[-2] for t in data("clocks")), 346006)
        records = data("diameter")
        self.assertEqual(len({tuple(t[:4]) for t in records}), 405)
        for a, b, i, j, n, rows in records:
            if not rows:
                continue
            A, B, C, D = map(box, [(a - i, b - j), (a, b - j), (a, b), (a - i, b)])
            if n < 2:
                rows = rows[1]
            for N, g, h, gap in rows[-1:]:
                self.assertEqual(sum(g), N)
                self.assertEqual(sum(h), N)
                self.assertTrue(contains([A, C, box(g)], B))
                self.assertTrue(contains([A, C, box(h)], D))

    def test_paths(self):
        self.assertEqual(render(run("knots", {})), render(data("knots")))
        self.assertFalse(data("links")["clean"])
        self.assertEqual(len(data("links")["common"]), 1)
        for z, g in data("links")["graphs"]:
            for paths in z:
                if paths:
                    self.assertLess(paths[1][1][2][0], paths[0][0][2][0])
        for p in data("residual")[::2]:
            self.assertEqual(p["runs"][2][:4], p["runs"][3][:4])
            self.assertLess(p["runs"][3][4], p["runs"][2][4])
            self.assertEqual(p["mix"][2][2:], [0, 9, 9])
            self.assertEqual(p["mix"][3][2:], [0, 0, 0])

    def test_weight_floor(self):
        z = data("minor")
        self.assertEqual(z["forced"], z["changed"])
        self.assertEqual(len(z["forced"]), 1311)
        self.assertEqual(z["trials"][1][:3], [1311, 0, 0])
        self.assertEqual(z["trials"][0][2], 1215)
        self.assertEqual(z["bounds"][7][0], 1310)
        self.assertEqual(z["bounds"][8][0], 1311)

    def test_costs(self):
        for _, _, _, cells in data("witness"):
            self.assertTrue(cells)
            for form, plan, dim, corner, face, vertices in cells:
                self.assertTrue(face)

                def price(q):
                    return q[0] + sum(F(x) * y for x, y in zip(p, q[1:], strict=True))

                for p in vertices:
                    self.assertTrue(all(0 <= F(v) <= 1 for v in p))
                    self.assertTrue(all(price(form) <= price(t[0]) for t in cells))
        for _, _, _, _, cells in data("sites")["palette"]:
            for (A, B, C), paths, d, poly in cells:
                self.assertEqual([c - a - b for a, b, c in zip(A, B, C)], d)
                for x, y, z in poly:
                    self.assertEqual(
                        d[0] * (1 - F(x) - F(y)) + d[1] * F(x) + d[2] * F(y), F(z)
                    )

    def test_rank_walks(self):
        from composition.twentyeight import double as d

        z = data("eleventh")
        for host, line, terms, levels, best in z["walks"]:
            for _, address in levels:
                h = terms
                for move, mode in address or []:
                    h = next(v for w, v in d.exchange(h) if list(w) == move)
                    if mode:
                        h = d.completion(h, [])
                self.assertEqual(d.tensor(h), d.tensor(terms))

    def test_placements(self):
        for n, signed, terms, pairs, rows in data("crossing")["walsh"]:
            for k, nnz, bill, _, factors, corrections in rows:
                self.assertEqual(k, len(factors))
                self.assertEqual(sum(bool(x) for x in corrections), nnz)
                for i, v in enumerate(corrections):
                    x, y = divmod(i, n)
                    self.assertEqual(
                        v + sum(a[x] * b[y] for a, b in factors),
                        (-1) ** ((x & y).bit_count()),
                    )

    def test_primary_failures(self):
        cases = [
            tests
            for panel in data("union")
            for _, splits in panel
            for _, tests in splits
        ]
        self.assertEqual(len(cases), 64)
        for group in cases:
            self.assertEqual(sorted(row[1] for row in group), [2, 2, 3, 3])
            for _, n, duties, (
                missing,
                traffic,
                gaps,
                _,
                outside,
                unmet,
            ), single in group:
                self.assertEqual(duties, [1] * n)
                self.assertEqual(single, [0] * n)
                self.assertEqual(sum(outside), traffic)
                self.assertEqual(sum(unmet), gaps)
                self.assertEqual(
                    missing, sum(x + y > 0 for x, y in zip(outside, unmet, strict=True))
                )
                self.assertEqual((missing, gaps), (n - 1, n - 1))

    def test_charges(self):
        from collections import Counter

        marks = data("marks")
        for span in (1, 2):
            self.assertEqual(
                Counter(t[7] for t in marks if t[1] == span), {0: 10, 1: 2, 2: 4, 4: 8}
            )
        groups = [
            {(t[0], t[4], t[5]): t[7] for t in marks if t[1] == s} for s in (1, 2)
        ]
        self.assertEqual(*groups)
        bill = [
            sum(col)
            for col in zip(*(x["memo"] for x in data("jones")["results"]), strict=True)
        ]
        self.assertEqual(bill[3], 2870)
        self.assertEqual(bill[5:], [40706838, 2870, 0, 40706838, 2870, 822922])

    def test_exchange(self):
        for tag, k, bound, stages in data("exchange"):
            length, _, _, _, front, by_cap, inventory = stages[-1]
            for mx, total, steps, u, v in front:
                self.assertEqual(u[3][: length + 1], v[3][: length + 1])
                self.assertEqual(
                    [mx, total, steps],
                    [max(u[0], v[0]), u[0] + v[0], len(u[3]) + len(v[3]) - 2],
                )
            if tag == "late1":
                self.assertEqual(length, 22)
                self.assertEqual([x[2] for x in front], [56])
            elif k == 0:
                self.assertEqual(
                    min((price, cap) for (cap, price), n in inventory if n), (87, 65)
                )

    def test_peak(self):
        from composition.thirtyeight.compiler import c, model

        for plan in [next(iter(c.schedules()))[2], data("held")["plan"]]:
            ops, full, _, uses = model(plan, 0)
            layer = {full}
            for count in (19, 12, 4, 0):
                children = {
                    m ^ (1 << i)
                    for m in layer
                    for i in ops
                    if m >> i & 1 and not m & ops[i]
                }
                layer = {
                    m
                    for m in children
                    if sum(1 for v, h in uses.items() if not v & m and h & (m | 1))
                    <= 16
                }
                self.assertEqual(len(layer), count)

    def test_paid_decisions(self):
        for name in ("packing", "quotes", "versions", "sites"):
            with self.subTest(panel=name):
                self.assertEqual(render(run(name, {})), render(data(name)))
        rows = data("faces")
        self.assertEqual(sum(r[3][0] > r[4][0] for r in rows), 22)
        self.assertEqual(sum(r[3][0] < r[4][0] for r in rows), 129)
        for _, _, none, early, late, either in rows:
            self.assertEqual(either[0], min(early[0], late[0]))
            self.assertGreaterEqual(none[0], max(early[0], late[0]))
        totals = {35: [0, 0], 39: [0, 0]}
        for _, n, _, policies, (price, bill, samples), _ in data("steering"):
            self.assertEqual(price, policies[int(n < 37)][1])
            self.assertEqual(bill, sum(64 * t[3] + t[4] + 1 for t in samples))
            totals[n][0] += price
            totals[n][1] += policies[0][1]
        self.assertEqual(totals, {35: [76032, 76176], 39: [78984, 78984]})

    def test_separation_and_overlap(self):
        for prices, columns, hist, losses in data("digits"):
            self.assertEqual(len(prices), 20)
            signatures = [v for v, _ in columns]
            for k, summary in enumerate(hist):
                sizes = [
                    len(set(zip(*g))) if g else 1 for g in combinations(signatures, k)
                ]
                self.assertEqual(summary, [len(sizes), max(sizes), sizes.count(20)])
            self.assertEqual(len(losses), hist[-1][-1])
            self.assertTrue(all(size == 14 for (row,) in losses for _, size, _ in row))
        for _, _, paid, lower, stats, rows in data("rdic"):
            self.assertEqual(paid, sum(row[3] for row in rows))
            self.assertEqual(lower, sum(row[4] for row in rows))
            for _, _, _, actual, floor, _, pairs, triple, _ in rows:
                forced = [0] * 4
                for _, a, b, both in pairs:
                    self.assertEqual([x & y for x, y in zip(a, b)], both)
                    forced = [x | y for x, y in zip(forced, both)]
                self.assertTrue(all(not y & ~x for x, y in zip(forced, triple)))
                self.assertEqual(
                    floor,
                    sum(
                        x.bit_count() + 2 * y.bit_count()
                        for x, y in zip(forced, triple)
                    ),
                )
                self.assertLessEqual(floor, actual)
        records = [r for _, _, _, tests in data("jets") for r in tests]
        self.assertEqual(len(records), 30)
        self.assertTrue(all(not r[-2] and r[-1] is None for r in records))

    def test_multiplication_traffic(self):
        standard, complete, frontier = data("crossing")["matmul"]
        self.assertEqual(standard[:4], [0, 8, 26, 0])
        self.assertEqual(complete[:4], [7, 0, 61, 12])
        self.assertIn([6, 4, 71, 12], [q[:4] for q in frontier])
        self.assertEqual(
            [(len(z), min(v[2][1] for v in z)) for z in data("signs")],
            [(12, 445084), (5, 454944)],
        )
        for _, _, _, success, _ in data("avoid"):
            self.assertEqual(success, 1)
        self.assertEqual(sum(rec[2] for rec in data("display")), 4304 * 4)
