"""Campaign XXXVII. Check certificates using only the archived public inputs."""

from itertools import combinations
from fractions import Fraction
import unittest

from composition.campaign37 import ARCHIVE, PANELS, render, run
from composition.thirtyseven.common import get, past


def data(name):
    return get(name, ARCHIVE)


class Campaign37(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(set(PANELS), {p.stem for p in ARCHIVE.glob("*.json")})
        for panel in PANELS:
            self.assertEqual(
                (ARCHIVE / (panel + ".json")).read_text(),
                render(data(panel)) + "\n",
                panel,
            )

    def test_delay_induction(self):
        # Independent check with exact geometric tail and integer floors
        # on each exponent. No search routine or floats in this proof.
        S = 10**15
        rows = data("delay")["rows"]
        self.assertEqual(min(t["rate"] for t in rows), 126385)
        self.assertLess(126385**3012, 3**642 * 100000**3012)
        for q in rows:
            rate = Fraction(100000, q["rate"])
            coeff = [-(-(S * rate ** (t + 1)) // 1) for t in range(1, 151)]
            tail = -(-(S * rate**152 / (1 - rate)) // 1)
            w = dict(q["weights"])
            h = w
            m = q["m"]
            self.assertEqual(min(w.values()), S)
            self.assertEqual(len(q["peaks"]), q["n"])
            for peak in q["peaks"]:
                self.assertEqual(max(h.values()), peak)
                new = {}
                for y in range(3 * m):
                    if y % 3 == 0:
                        continue
                    a = y
                    value = tail * peak
                    for c in coeff:
                        a = (2 * a) % (3 * m)
                        if a % 3 == 1 and a // 3 % 3:
                            value += c * h[a // 3]
                    new[y] = (value + S - 1) // S
                h = new
                m *= 3
            self.assertTrue(all(v <= w[y % q["m"]] for y, v in h.items()))

    def test_harmonic(self):
        from composition.thirtythree.disclosure import signals

        t = data("harmonics")
        self.assertEqual(sum(len(x) == 2 for x in t["terms"]), 2)

        def verify(g, *_):
            part = {
                x
                for x, a, b in g
                if sum(all(x >> j & 1 for j in m) for m in t["terms"]) % 2
            }
            self.assertEqual(sorted(part), t["answers"])
            for E in t["restrictions"]:
                nodes = {i for e in E for i in e}
                self.assertEqual(len(nodes), 14)
                self.assertEqual(
                    set(map(tuple, E)), set(combinations(sorted(nodes), 2))
                )
            for side, (n, _, colors) in enumerate(t["proof"]):
                self.assertLessEqual(n, 13)
                C = dict(colors)
                self.assertTrue(set(C.values()) <= set(range(n)))
                for x, a, b in g:
                    if (x in part) == (not side):
                        self.assertNotEqual(C[a], C[b])

        signals(verify)

    def test_codes(self):
        for q, k, cap, _, total, date, fee, G, _ in data("codes"):
            self.assertEqual((len(G), cap, fee), (8, 15, 116 if q == 2 else 114))
            for cost, w in G:
                self.assertEqual(
                    cost, sum(1 + a + abs(a - b) for a, b in zip(w, [0] + w)) + w[-1]
                )
            for (_, w), (_, v) in combinations(G, 2):
                self.assertGreaterEqual(sum(a != b for a, b in zip(w, v)), 4)

            bins = {}
            for _, w in G:
                bins.setdefault(w[date], set()).add(tuple(w[:date]))
            self.assertEqual(fee + sum((len(x) + 1) // 2 for x in bins.values()), total)
            self.assertEqual(total, 118 if q == 2 else 117)

    def test_triangle_master(self):
        from composition.thirtyfive.digits import system, extend, check

        A, B = [set(t["separate"][0]) for t in past(30, "digits")]
        common = sorted(A & B)
        self.assertEqual(len(common), 429)
        layouts = past(34, "digits")[0]["rows"]
        for (extra, chosen, losers, wins), allowed in zip(
            data("digits"), (A - B, B - A, A ^ B), strict=True
        ):
            self.assertEqual(sorted(allowed), extra)
            self.assertEqual(len(chosen), 2)
            self.assertEqual([r[0] for r in wins], list(range(360, 400, 2)))
            self.assertFalse(set.intersection(*(set(bad) for j, bad, v in losers)))
            clauses = common + extra
            for j, bad, v in losers:
                price, n, R = system(clauses, layouts[j][0])
                self.assertTrue(set(v) <= set(range(n)))
                self.assertLessEqual(sum(x < price for x in v), 84)
                self.assertEqual(
                    [
                        i
                        for i, (_, X, _) in enumerate(R[429 : len(clauses)])
                        if set(X).isdisjoint(v)
                    ],
                    bad,
                )
                self.assertTrue(set(bad) & set(chosen))
                for b, x, y in R[:429] + R[len(clauses) :]:
                    self.assertGreaterEqual(
                        sum(i in v for i in x) - sum(i in v for i in y), b
                    )
            for j, _, cuts, proof in wins:
                price, n, R = system(clauses, layouts[j][0])
                rows = R[:429] + [R[429 + i] for i in chosen] + R[len(clauses) :]
                check(extend((price, n, rows), cuts), proof, 84)

    def test_partitions(self):
        from math import prod
        from collections import Counter

        self.assertEqual(render(run("fold", {})), render(data("fold")))
        for g in data("fold"):
            counts = Counter(x for group in g["maximal"] for x in group)
            self.assertEqual(Counter(counts.values()), {1: 496, 2: 12, 4: 4})
            self.assertEqual(prod(counts.values()), 1 << 20)
            self.assertEqual(len(g["proof"]["edges"]), 90)
            self.assertEqual(len(g["private"]), 228)
            self.assertTrue(all(g["private"]))

    def test_replays(self):
        for name in (
            "dispatch",
            "planes",
            "wires",
            "fox",
            "knots",
            "search",
            "jets",
            "quotes",
            "faces",
            "links",
        ):
            with self.subTest(panel=name):
                self.assertEqual(render(run(name, {})), render(data(name)))
        d = data("dispatch")
        self.assertEqual(len(d["rows"]), 84)
        self.assertEqual(min(t[3] for t in d["rows"]), d["best"][0])
        self.assertEqual(d["best"][0], 1022)
        self.assertEqual(min(t[3] for t in d["rows"][5:]), 1043)

    def test_plane_lifts(self):
        self.assertEqual(len(data("clocks")), 132)
        self.assertTrue(all(len(v) == 1 and not flat for v, flat, _ in data("clocks")))
        rows = data("planes")
        self.assertEqual(len(rows), 29)
        for i, j, rank, dims, trials in rows:
            if rank > 4:
                continue
            self.assertEqual((rank, dims, len(trials)), (4, [1] * 3, 3))
            self.assertFalse(any(t[2] for t in trials))

    def test_chiral_rectangle(self):
        from composition.thirtythree.optics import instruments
        from functools import cache

        qs, prices = instruments()
        t = data("optics")["rectangle"]
        menu = set()
        for q, (cost, _) in zip(qs, prices):
            ans = [q[i] for i in t]
            groups = tuple(
                sorted(
                    sum(1 << j for j, v in enumerate(ans) if v == a) for a in set(ans)
                )
            )
            menu.add((cost, groups))
        self.assertEqual(menu, {(8, (15,)), (9, (15,)), (8, (3, 12)), (9, (5, 10))})

        # Exact minimax on all four possibilities. A response absent
        # from this alphabet spends a lie for every remaining truth.
        @cache
        def game(state, f):
            if sum(v >= 0 for v in state) <= 1:
                return 0
            jobs = []
            for cost, groups in menu:
                if len(groups) == 1:
                    continue
                children = [
                    tuple(max(-1, e - int(not g >> i & 1)) for i, e in enumerate(state))
                    for g in (*groups, 0)
                ]
                if state in children:
                    continue
                bills = [game(child, f) for child in children]
                if f:
                    bills.append(game(state, f - 1))
                jobs.append(cost + max(bills))
            return min(jobs)

        for e in range(4):
            for f in range(4):
                self.assertEqual(game((e,) * 4, f), 25 * e + 17 + 9 * f)

    def test_pascal(self):
        for n, h, b, g, r, strict, _, _, w, stats in data("pascal"):
            self.assertEqual(h * (n - 1) + b, (n - 1) ** 2 + 2 * (n - 1))
            self.assertLessEqual(max(map(abs, w)), b)
            self.assertTrue(all(a + c > 2 * v for a, v, c in zip(w, w[1:], w[2:])))
            self.assertEqual(strict[0], 1)
            for x, y in zip(strict, strict[1:]):
                self.assertEqual(y, x + 1 + (x + h) // Fraction(r))
            self.assertGreater(sum(strict), 2 * b)
            self.assertEqual(Fraction(stats[-1]), -Fraction(r) / (100 * h))
            self.assertEqual(Fraction(stats[-2]), -(1 + Fraction(r)) / (100 * h))
            self.assertLess(Fraction(stats[2]), Fraction(1, 2))
            self.assertEqual(stats[0], 2 * n * (n - 1) * (n - 2))

    def test_packing_path(self):
        from composition.thirtyseven.readers import packs, bound

        panel = packs()
        p = data("readers")["proof"]
        self.assertEqual(render(bound(panel)), render(p))
        self.assertEqual([len(g) for w, g in panel["packs"]], [83, 80, 61])
        self.assertEqual(len(p["disjoint"]), 24)
        self.assertEqual(
            len(set(x for _, g in p["disjoint"] for x in g)),
            sum(len(g) for _, g in p["disjoint"]),
        )
        self.assertEqual(p["required"], 5)
        self.assertEqual(sum(r[1] for r in data("readers")["trees"]), 52173)
        for case, i, g, row in data("packing")["records"]:
            self.assertEqual(row["bound"], row["rows"][0][-1][-1][0])

    def test_resets(self):
        from composition.thirtythree.marks import replay, m

        _, games = m.prepare()
        for lifetime, d, r, f, rent, price, steps in data("marks"):
            if steps:
                self.assertEqual(
                    replay(games[14], d, f, steps, 2, rent, lifetime + 1, r)[0], price
                )
            else:
                self.assertEqual((d, r, price), (3, 1, -1))

    def test_measurement_controls(self):
        from collections import Counter

        self.assertEqual(len(data("versions")), 32)
        for i, n, h, G in data("versions"):
            one, first, free = [min(t[1] for t in s) for s in G]
            self.assertEqual(first, free)
            self.assertLess(first, one)
        for row in data("angles"):
            self.assertEqual(row["populations"], [42] * 9)
            for k, weights, counts in row["matched"]:
                self.assertEqual(weights[1::3], [weights[1]] * 3)
                for j, (u, v, n, h) in enumerate(weights):
                    self.assertLessEqual(h, n)
                    self.assertEqual((u ^ v).bit_count(), 6 + 2 * (j % 3))
        self.assertEqual(Counter(t[-1][0] for t in data("compiler")), {3: 144})
        self.assertEqual(len(data("founders")["rewire"]["gains"]), 30)
        for _, rows in data("meta").items():
            for record in rows[1:]:
                self.assertEqual(
                    [x[:3] for x in record[1]], [x[:3] for x in rows[0][1]]
                )
        for t in data("rdic"):
            self.assertEqual(t[-1], 0)
            self.assertEqual(len(t[2]), 11)
            self.assertEqual(min(row[2] for row in t[2]), 1)
        self.assertEqual([len(z) for z in data("walsh")], [2] * 4)
        for i in [0, 1]:
            V = [{tuple(row) for row in q[i]["dates"]} for q in data("walsh")]
            self.assertTrue(V[3] <= V[1] <= V[0] and V[3] <= V[2] <= V[0])

    def test_witness_mixtures(self):
        # Recover every retained price at the former 2:1 mixture,
        # pruning dominated caps only after evaluating the new envelope.
        old = get("witness")
        self.assertEqual(sum(len(s[2]) for s in old), 1001)
        for (p, s, cap, options), (a, b, front, m) in zip(
            data("witness"), old, strict=True
        ):
            self.assertEqual((p, s), (a, b))
            offers = {(cap, 0)} | {
                (c, 2 * x + y)
                for c, lower, r, x, y, _ in options
                if Fraction(lower) <= 1 <= Fraction(r)
            }
            efficient = {
                (c, v)
                for c, v in offers
                if not any(j <= c and u <= v and (j, u) != (c, v) for j, u in offers)
            }
            self.assertEqual(efficient, {tuple(t[:2]) for t in front})

    def test_walks(self):
        from composition.thirtythree.routes import earlier, e

        base = {tuple(t["case"]): t["base"] for t in earlier("exchange")["rows"]}
        for tag, k, b, stages in data("exchange"):
            for depth, _, _, ok in stages:
                *costs, u, v = ok
                self.assertEqual(costs, [max(u[0], v[0]), u[0] + v[0], u[1] + v[1]])
                self.assertEqual(u[-1][: depth + 1], v[-1][: depth + 1])
                for price, n, case, path in (u, v):
                    self.assertEqual(n, len(path) - 1)
                    self.assertIn(case[-1], path)
                    g = e.graph(tuple(case))
                    self.assertEqual(path[0], path[-1])
                    self.assertEqual(
                        e.travel(tuple(case), path)[k], price + base[tuple(case)][k]
                    )
                    self.assertTrue(
                        e.old.selections(
                            e.old.reading(tag, e.old.spelling(g, path, case[2]))
                        )[0]
                    )
            self.assertEqual(stages[-1][-1][1], b[1])

    def test_all_physical_slots(self):
        self.assertTrue(
            all(
                not r["unresolved"] and not r["counts"]
                for r in data("jones")["results"]
            )
        )
        for r, (i, groups, counts) in zip(
            data("jones")["results"], data("signatures"), strict=True
        ):
            self.assertEqual(r["edit"], i)
            self.assertGreater(counts[2], 0)
            for (n, m, G), size in zip(groups, r["filtered"][2:], strict=True):
                ids = [i for h in G for i in h[1:]]
                self.assertEqual(
                    (len(ids), len(set(ids)), n, m), (size, size, size, len(G))
                )
        for k, r in data("variations")["front"]:
            self.assertFalse(r["winners"])
            self.assertEqual(r["counts"][-1], r["rejected"])
        self.assertEqual(len(data("variations")["exchanges"]), 8)
        self.assertEqual(data("tenth")["coverage"]["sample"], 13301)
        self.assertEqual(data("tenth")["hits"], [])
        self.assertFalse(
            any(mask < 0 for *_, r in data("suppliers") for _, mask, side, lb in r)
        )
        self.assertEqual(data("smooth")["levels"][-1], [26759, 25154, 736])

    def test_incoming_pairs(self):
        for (size, n, rows), (control, exact), (old_size, old_n, old) in zip(
            data("union"), data("neighbours"), get("union"), strict=True
        ):
            self.assertEqual((size, n), (old_size, old_n))
            self.assertEqual((control, size, len(rows)), (6900, 6900, 16))
            total = left = 0
            for (j, (base, empty, single, relaxed, tests)), (k, pairs, wins), (
                i,
                earlier,
            ) in zip(rows, exact, old, strict=True):
                self.assertEqual((j, k), (i, i))
                self.assertTrue(empty and relaxed and single is None)
                self.assertEqual(len(base), 4)
                self.assertEqual(len(tests), 108)
                unresolved = set()
                for (src, count, rest), (vertices, value) in zip(
                    tests, earlier, strict=True
                ):
                    self.assertFalse(value)
                    self.assertEqual(set(vertices), set(base) | {src})
                    self.assertTrue(set(vertices).isdisjoint(rest))
                    self.assertLessEqual(len(rest), count)
                    total += count
                    left += len(rest)
                    unresolved.update(tuple(sorted((src, z))) for z in rest)
                self.assertEqual(len(unresolved), pairs)
                self.assertEqual(wins, [])
            self.assertEqual((total, left), (259408, 29312))

    def test_cost_switch(self):
        first = min(
            Fraction(lbound)
            for p, s, c, opts in data("witness")
            for cap, lbound, *_ in opts
            if Fraction(lbound) > 0
        )
        self.assertEqual(first, Fraction(1, 65))
        hits = []
        for j, (p, s, c, opts) in enumerate(data("witness")):
            if any(Fraction(lo) == first for _, lo, *_ in opts):
                hits.append((j, p, s))
                lines = {
                    (2 * a, b)
                    for cap, lo, hi, a, b, _ in opts
                    if cap == 2 and Fraction(lo) <= first <= Fraction(hi)
                }
                self.assertEqual(lines, {(12, 834), (16, 574)})
                self.assertEqual({a + b * first for a, b in lines}, {12 + 834 * first})
        self.assertEqual(hits, [(19, 919, 1), (45, 935, 1)])
        q = data("delay")
        self.assertEqual(q["fraction"], "251/642")
        self.assertLess(126385**3012, 3**642 * 100000**3012)
