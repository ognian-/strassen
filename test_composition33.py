"""Campaign XXXIII certificate checks without access to the sibling repository."""

import unittest
from collections import Counter
from itertools import combinations
from fractions import Fraction as F

from composition.campaign33 import ARCHIVE, PANELS, render, run
from composition.thirtythree.common import get
from composition.thirtythree.rival import word
from composition.thirtythree.compiler import replay, schedules
from composition.thirtytwo.fold import replay as simulate
from composition.thirtyone.attachments import spine


def data(name):
    return get(name, ARCHIVE)


class Campaign33(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(
            set(PANELS) | {"geometry_pilot", "rival_pilot"},
            {p.stem for p in ARCHIVE.glob("*.json")},
        )
        for name in PANELS:
            self.assertTrue(data(name), name)

    def test_regeneration(self):
        for name in [
            "components",
            "loops",
            "links",
            "pascal",
            "winners",
            "exceptional",
            "eml",
            "recovery",
            "jets",
            "optics",
            "packing",
            "rotations",
            "witness",
        ]:
            with self.subTest(name=name):
                self.assertEqual(render(run(name, {})), render(data(name)))

    def test_stems(self):
        named = data("stems") + data("trace")["examples"]
        self.assertEqual(len(set(tuple(g) for g, _ in named)), 5)
        for group, (_, costs, tree) in named:
            self.assertEqual(len(tree), 94)
            self.assertEqual(tree[-1].bit_count(), 95)
            for x, y in combinations(tree, 2):
                self.assertIn(x & y, (0, x, y))
            self.assertEqual(
                [i for i, v in enumerate(costs, 1) if v == min(costs)], group
            )
        for mode, m in data("winners")["modes"].items():
            self.assertEqual(len(m["tests"]), 306)
            self.assertEqual(sum(r[3] for r in m["tests"]), 92)
            self.assertEqual(
                {tuple(g) for g, _ in m["bounds"]}, {tuple(g) for g, _ in named}
            )
            self.assertEqual(len(get("stems")[mode][-1]["joints"]), 45)
            for i, j, w, b in m["tests"]:
                self.assertEqual(b, any(i in g and j not in g for g, _ in named))
                if b:
                    self.assertIn(i, named[w][0])
                    self.assertNotIn(j, named[w][0])
        self.assertEqual(len(data("winners")["readings"]), 3)

    def test_rates(self):
        panel = data("delay")
        # Independent exact geometric sums, without upward rounding.
        for r in panel["rates"]:
            m = r["m"]
            W = dict(r["weights"])
            z = F(10000, r["rate"])

            def transform(n, d):
                powers = [
                    z ** (a + 1) / (1 - z ** (2 * n)) for a in range(1, 2 * n + 1)
                ]
                out = {}
                for y in range(3 * n):
                    if y % 3:
                        out[y] = sum(
                            v * d[((y << a) - 1) // 3 % n]
                            for a, v in enumerate(powers, 1)
                            if (y << a) % 9 in (4, 7)
                        )
                return out

            h = transform(m, W)
            self.assertLessEqual(max(h.values()), r["one"])
            self.assertTrue(all(v <= W[y % m] for y, v in transform(3 * m, h).items()))
        self.assertLess(F(12664, 10000) ** 60, 3**13)
        for d, L, rows, census in panel["scan"]["witness"]:
            for leaf, v, e in rows:
                t = spine(leaf)
                self.assertEqual((t[v], t[1]), (d, d + L))
                self.assertLessEqual(len(e), 3)
            self.assertEqual(len(set(v for _, v, e in rows)), census[0])

    def test_unequal(self):
        panel = data("rival")
        for d, u, v, x, y in panel["hierarchy"]:
            self.assertEqual(word(x[0], 1, d), x)
            self.assertEqual(word(y[0], 1, d), y)
            self.assertNotEqual(x[1] % 4, y[1] % 4)
            self.assertEqual(word(x[0], 1, 2)[1], word(y[0], 1, 1)[1])
        self.assertFalse(panel["panel"]["minus"]["first"])
        for name, r in panel["panel"].items():
            self.assertEqual(r["marks"][1]["levels"][2][1], r["hits"][3])
            for _, x, y in r["first"].values():
                self.assertEqual(x[1], y[1])
                for path in (x, y):
                    self.assertEqual(word(path[0], 1, len(path[2])), path)

    def test_schedules(self):
        obj = data("compiler")
        for (tag, cut, plan), row in zip(schedules(), obj["rows"], strict=True):
            for peak, work, path in row[-2:]:
                self.assertEqual(peak, 17)
                self.assertEqual(sorted(path), list(range(19, 19 + len(plan["ops"]))))
                replay(plan, path)
        self.assertEqual(len(obj["faces"]), 118)
        self.assertTrue(all(r[2] == r[-2][0] == r[-1][0] for r in obj["faces"]))
        for job in data("links")["walsh"]:
            self.assertLessEqual(max(job["tailLoads"]), 21)
            a, b = job["tests"]
            self.assertFalse(a["defect"])
            self.assertEqual(
                b["defect"][2:4], [22, False] if job["id"] == 1 else [21, True]
            )
            self.assertTrue(b["links"]["missing_out3"])
            self.assertEqual(a["slack"], b["slack"])

    def test_packets(self):
        fold = data("fold")
        exact = {}
        for x, y, n, results in fold["orders"]:
            for extra, mode, r in results:
                if "go" in r:
                    simulate(x, y, r["groups"], r["go"])
                    self.assertEqual(n + extra, len(r["groups"]))
                    if not extra:
                        exact[x, y] = n
        self.assertEqual(len(exact), 60)
        for a, b in [(1, 256), (8, 128), (32, 2)]:
            self.assertLess(exact[a, b], exact[b, a])
        for z in data("union"):
            self.assertEqual(
                Counter(len(row[3]) for row in z["records"]), {0: 31, 1: 66}
            )
            self.assertTrue(
                all(not row[4] or row[4][1] is None for row in z["records"])
            )
        for r in data("rdic"):
            self.assertEqual(r["base"], r["after"])
            for _, _, bits, _, blocks, _ in r["changed"]:
                masks = {
                    sum(1 << j for j, t in enumerate(blocks) if t[k] >> i & 1)
                    for k, h in enumerate(bits)
                    for i in range(h.bit_length())
                    if h >> i & 1
                }
                self.assertNotIn(0, masks)
                self.assertFalse({3, 5, 6} <= masks)

    def test_signed(self):
        net = data("net")
        self.assertEqual(len(net["records"]) + len(net["failures"]), 768)
        for _, signs, n, rays, rest in net["records"]:
            self.assertEqual(n + len(rays) + len(rest), 7315)
        self.assertEqual(len(net["failures"]), 64)
        self.assertEqual(
            sum(any(not v[1] for v in rows) for i, s, rows in data("exceptional")), 40
        )
        self.assertEqual({v[-1] for v in data("clocks")["tolerance"]}, {"1/40"})
        for t in data("clocks")["geometry"]["simplex"]:
            self.assertLessEqual(F(t["lower"]), F(t["upper"]))
        self.assertEqual(data("sixth")["starts"], 2400)
        self.assertFalse(data("sixth")["hits"])
        self.assertEqual(sum(len(r[-1]) for r in data("suppliers")), 4)

    def test_cliques(self):
        z = data("knots")
        edges = {tuple(pair) for pair in z["cycles"]["edges"]}
        group = z["cliques"]
        self.assertEqual(len(set(sum(group, []))), sum(map(len, group)))
        for g in group:
            self.assertTrue(all(tuple(sorted(p)) in edges for p in combinations(g, 2)))
        self.assertFalse(
            any(tuple(sorted(p)) in edges for p in combinations(z["independent"], 2))
        )
        self.assertEqual(z["words"][1]["best"][0], 14)
        self.assertEqual(len(z["words"][1]["ties"]), 470)

    def test_checkpoints(self):
        rows = data("rotations")
        self.assertEqual(len(rows["control"]), 384)
        self.assertEqual(len(rows["pairs"]), 576)
        self.assertTrue(all(a[0] == b[0] for k, a, b in rows["pairs"]))
        for i in range(16):
            for sp in range(3):
                for f in [1, 2]:
                    single = min(
                        x
                        for x, y in rows["control"][
                            i * 24 + sp * 2 + f - 1 : i * 24 + 24 : 6
                        ]
                    )
                    double = min(
                        z[0]
                        for k, y, z in rows["pairs"][i * 36 : i * 36 + 36]
                        if k[1:] == [sp, f]
                    )
                    self.assertEqual(single, double)

    def test_traffic(self):
        from heapq import heapify, heappop, heappush
        from functools import reduce
        from operator import or_

        previous = {tuple(k): v for k, v in get("transport")}
        self.assertEqual(len(data("transport")), 3)
        for key, r in data("transport"):
            old = previous[tuple(key)]["front"]
            self.assertEqual(key[1], 170880)
            for k, price, *_ in old:
                self.assertLessEqual(min(t for j, t, *_ in r["front"] if j <= k), price)
            all_rows = reduce(or_, [m for m, *_ in old[0][-1]])
            for k, price, hist, code in r["front"]:
                self.assertEqual(
                    k, reduce(or_, [a | b for m, a, b in code]).bit_count()
                )
                self.assertEqual(all_rows, sum(m for m, a, b in code))
                self.assertEqual(all_rows, reduce(or_, [m for m, a, b in code]))
                counts = [
                    sum(1 + i % 3 for i in range(all_rows.bit_length()) if m >> i & 1)
                    for m, a, b in code
                ]
                self.assertEqual(sorted(counts, reverse=True), hist)
                heapify(counts)
                result = 0
                while len(counts) > 1:
                    n = heappop(counts) + heappop(counts)
                    result += n
                    heappush(counts, n)
                self.assertEqual(result, price)

    def test_fault_locations(self):
        from composition.twentynine.signed import m, index
        from composition.thirty.common import old

        _, trials = m.prepare()
        rows = iter(data("witness"))
        for trial, report in zip(trials, old("signed")["reports"], strict=True):
            states, bit, goals = trial[3]
            all_rows = (1 << len(states)) - 1
            cover = index(goals)

            def parts(q):
                self.assertTrue(0 <= q < bit * 2)
                return [
                    sum(
                        1 << j for j, x in enumerate(states) if (x & q).bit_count() == k
                    )
                    for k in range(q.bit_count() + 1)
                ]

            for p, _, replies in report["faults"]:
                for s, h, *_ in replies:
                    i, j, _, cap, (paid, u, choices) = next(rows)
                    self.assertEqual([i, j], [p, s])
                    self.assertEqual(parts(p)[s], h)
                    self.assertEqual(
                        paid, u.bit_count() + max(z.bit_count() for g, z in choices)
                    )
                    self.assertEqual(parts(u), [g for g, z in choices])
                    seen = [0] * 4
                    worst = 0
                    for g, z in choices:
                        for f in parts(z):
                            modes = [
                                h & g & f,
                                (~h) & g & f,
                                h & (~g) & f,
                                h & g & (~f),
                            ]
                            for position, t in enumerate(modes):
                                seen[position] |= t
                            candidates = sum(modes)
                            self.assertEqual(candidates, (h & g) | ((h ^ g) & f))
                            worst = max(worst, len(cover(candidates)))
                    self.assertEqual(worst, cap)
                    self.assertEqual(seen[:3], [h, all_rows ^ h, h])
            cover.cache_clear()
        self.assertIsNone(next(rows, None))

    def test_graph_measurements(self):
        for size, n, base, gain in [
            ("small", 36802, 1469015, 1314365),
            ("large", 484, 53297, 46645),
        ]:
            r = data("search")[size]
            graphs = r["graphs"]
            self.assertEqual(sum(row["tasks"] for row in graphs.values()), n)
            for queue in ("forward", "reverse"):
                self.assertEqual(
                    sum(row[queue + "_loops"] for row in graphs.values()), base
                )
                self.assertEqual(
                    sum(row[queue + "_loops_clades"] for row in graphs.values()), gain
                )
                tl = graphs["tl_only"]
                self.assertEqual(tl[queue + "_loops"], tl[queue + "_loops_clades"])
        panel = data("temporal")
        self.assertEqual(panel["distances"], panel["deletions"] + 276 * 105)
        self.assertFalse(panel["proof"])
        self.assertEqual(
            [
                sum(r[11] for r in panel["rows"] if r[4] == tag)
                for tag in ["price", "direct", "gaps", "window", "permuted", "twice"]
            ],
            [12, 13, 13, 13, 12, 13],
        )

    def test_control_totals(self):
        tables = {tuple(k): v for k, v in get("transport")}
        for expected in [([53, 341], [62, 268]), ([53, 338], [61, 268])]:
            self.assertEqual(
                tuple(
                    [sum(r["front"][i][j] for r in tables.values()) for j in [0, 1]]
                    for i in [0, -1]
                ),
                expected,
            )
            tables.update((tuple(k), v) for k, v in data("transport"))
        pairs = list(zip(data("witness"), get("sensors")["damaged"], strict=True))
        self.assertEqual(len(pairs), 407)
        self.assertEqual(sum(z[3] < row[5][0] for z, row in pairs), 31)
        self.assertEqual(sum(z[3] < row[4] for z, row in pairs), 246)
        self.assertEqual(max(z[3] for z, row in pairs), 8)
        self.assertTrue(
            all(
                u[1]["front"]
                == [[17, 16, 15], [18, 16, 14], [12, 11, 10], [12, 11, 10]]
                and u[1]["audited"] == 300
                for u in data("packing")
            )
        )
        self.assertEqual(
            sum(
                a[1][0][1] is not None and a[1][1][1] is not None for a in data("ranks")
            ),
            13,
        )
        self.assertEqual([v for _, v, _ in data("components")], [[9, 4, 4]] * 3)

    def test_contact(self):
        from composition.thirtythree.contact import tree, shortcut

        rows = get("attachments")["forecast"]["rows"]
        panel = data("contact")
        for r, log in zip(rows, panel["log"], strict=True):
            d = tree(r[2], 17)
            for a, b in zip(log[::2], log[1::2], strict=True):
                self.assertEqual((a[0], a[2:4]), (b[0], b[2:4]))
                for row in [a, b]:
                    self.assertEqual(shortcut(d, row[1]), row[6])
        self.assertEqual(
            [sum(r[3] for r in panel["errors"] if r[0] == m) for m in range(8)],
            [11049, 11477, 11065, 11170, 11606, 11734, 11604, 11738],
        )


if __name__ == "__main__":
    unittest.main()
