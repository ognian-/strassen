"""Campaign XXXV. Check certificates using only the archived public inputs."""

from itertools import combinations
from fractions import Fraction
import unittest

from composition.campaign35 import ARCHIVE, PANELS, render, run
from composition.thirtyfive.common import get, past


def data(name):
    return get(name, ARCHIVE)


class Campaign35(unittest.TestCase):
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
        self.assertEqual(min(t["rate"] for t in rows), 12640)
        self.assertLess(12640**708, 3**151 * 10000**708)
        for q in rows:
            rate = Fraction(10000, q["rate"])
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

    def test_triangle(self):
        from composition.thirtyfive.digits import (
            old,
            system,
            check,
            extend,
            audit,
            reprice,
        )

        for base, ref, t, count in zip(
            old("digits"), get("digits"), data("digits"), [7, 12], strict=True
        ):
            clauses = base["separate"][0]
            self.assertEqual(len(t["gaps"]), count)
            self.assertEqual(t["gaps"], reprice(ref)["gaps"])
            problem = system(clauses, ref["rows"][360][0])
            core = audit(problem, t["core"], len(clauses))
            proof = t["certificate"]
            rows = extend(core, proof["cuts"])
            check(rows, proof["proof"], 85)
            self.assertEqual(ref["rows"][360][2][2][:2], [19, 86])
            self.assertEqual(
                len(set(h for h, _ in t["core"])), 127 if count == 7 else 125
            )
            for i, (_, w) in enumerate(t["core"]):
                self.assertEqual(set(w).intersection(core[2][i][1]), set())

    def test_replays(self):
        from composition.thirtytwo.fold import replay

        for (x, y, spare), arms, clauses in data("packets"):
            if spare:
                groups, go = arms[0]["proof"]
                self.assertEqual(len(groups), 229)
                self.assertEqual(sorted(sum(groups, [])), list(range(512)))
                replay(x, y, groups, go)
            else:
                self.assertTrue(all(g["stopped"] for g in arms))
        q = data("dispatch")
        self.assertEqual((len(q), min(t[3] for t in q)), (149, 1027))
        self.assertEqual(sum(t[4] for t in q), 1349830)
        self.assertEqual(render(run("dispatch", {})), render(q))

    def test_orbits(self):
        q = data("knots")
        edges = {tuple(sorted(e)) for e in past(33, "knots")["cycles"]["edges"]}
        independent = {x for t in q["components"] for x in t[2]}
        self.assertEqual(len(edges), 27825)
        self.assertEqual(len(independent), 188)
        self.assertTrue(
            all(i not in independent or j not in independent for i, j in edges)
        )
        self.assertEqual(len(q["readers"]), 26)
        self.assertTrue(all(not t[-1] for t in q["readers"]))

    def test_optics(self):
        q = data("optics")
        self.assertEqual(q["erasure"][-1][0], 60)
        edges = get("optics")["jets"]
        for d, _, terms, ids in data("jets"):
            if ids:
                self.assertTrue(len(ids) % 2)
                for m in range(1024):
                    if m.bit_count() <= d:
                        self.assertEqual(
                            sum(
                                ((a & m) == m) ^ ((b & m) == m)
                                for a, b in (edges[i] for i in ids)
                            )
                            % 2,
                            0,
                        )
            else:
                self.assertEqual(d, 3)
                for a, b in edges:
                    self.assertEqual(
                        sum(((a & m) == m) ^ ((b & m) == m) for m in terms) % 2, 1
                    )
        self.assertEqual(sum(x[4] < x[5] for x in data("disclosure")["faces"]), 6)
        self.assertEqual(data("disclosure")["harmonics"][1][-1][2][0][2], [3, 17, 18])

    def test_packing(self):
        q = data("packing")
        self.assertEqual(q["bound"], 10)
        panel = get("packing")
        for k, rows, trials in q["rows"]:
            budget, v = trials[-1]
            if k == -1:
                self.assertEqual(budget, 10)
            self.assertEqual(sorted(sum(v["parts"], [])), list(range(len(rows))))

            def replay(x, fault, tree, paid):
                self.assertLessEqual(paid, budget)
                if len(tree) == 1:
                    self.assertTrue(tree[0] & panel["goals"][1][x])
                    return
                j = 1 + int(not (panel["probes"][6 + tree[0]] >> x & 1))
                replay(x, fault, tree[j], paid + 1)
                if fault:
                    replay(x, False, tree[3 - j], paid + 1)

            for g, tree in zip(v["parts"], v["trees"], strict=True):
                for i in g:
                    c, s, d = rows[i]
                    for x in range((c | s).bit_length()):
                        if (c | s) >> x & 1:
                            replay(x, c >> x & 1, tree, d + 1)

    def test_walsh(self):
        for row in data("walsh"):
            bits = 0
            for key, novel, prices in row["proofs"]:
                self.assertFalse(novel & bits)
                bits |= novel
            self.assertEqual(
                bits, sum(1 << (a + 13 * b + 169 * c) for a, b, c in row["dates"])
            )
            self.assertFalse(row["better"] or row["lost"])
        for q in data("links"):
            self.assertNotEqual(*q["window"][-1][1:])
            self.assertTrue(
                q["audit"][:2] == [1, 0] or any(z[:2] == [1, 0] for t, z in q["orders"])
            )

    def test_policies(self):
        q = data("meta")
        for name, (chart, lazy, hybrid) in q.items():
            self.assertEqual(chart[1], lazy[1])
            self.assertLess(lazy[0]["chart_edges"], chart[0]["chart_edges"])
            self.assertEqual(lazy[0]["joins"], chart[0]["joins"])
        self.assertEqual(
            sum(x[2] != y[2] for x, y in zip(q["native"][1][1], q["native"][2][1])), 195
        )
        self.assertEqual(min(t[1] for t in data("readers")["readers"]["results"]), 80)
        self.assertEqual(
            [len(g[1]) for g in data("readers")["sites"].values()], [143, 138]
        )
        self.assertEqual(data("eighth")["coverage"]["open"], 5892937)
        self.assertEqual(len(data("marks")), 92)
        for t in data("jones")["results"]:
            self.assertFalse(t["unresolved"] or t["counts"])
        self.assertEqual(sum(bool(t[5] and t[5][1] < t[1]) for t in data("returns")), 1)

    def test_fractional_cover(self):
        from collections import Counter

        edges = {tuple(sorted(e)) for e in past(33, "knots")["cycles"]["edges"]}
        vertices = set().union(*edges)

        def certify(active, limit, proof):
            i = proof[0]
            if i is not None:
                self.assertIn(i, active)
                certify(active - {i}, limit, proof[1])
                certify(
                    {v for v in active - {i} if tuple(sorted((i, v))) not in edges},
                    limit - 1,
                    proof[2],
                )
                return
            total = 0
            counts = Counter()
            for w, g in proof[1]:
                self.assertTrue(w >= 0 and isinstance(w, int))
                self.assertEqual(len(set(g)), len(g))
                self.assertTrue(all(e in edges for e in combinations(sorted(g), 2)))
                total += w
                for v in g:
                    counts[v] += w
            self.assertTrue(all(counts[v] >= 10**7 for v in active))
            self.assertLess(total, limit * 10**7)

        certify(vertices, 189, data("cliques")["proof"])

    def test_readers(self):
        from composition.thirtyfive.readers import cover

        self.assertEqual(cover(), data("readers")["readers"])
        for mode, (sites, records, n, m) in data("readers")["sites"].items():
            edges = {
                tuple(q) for q in past(32, "stems")[mode][-1]["halfspaces"]["edges"]
            }
            signs = edges | {(j, b, i, a) for i, a, j, b in edges}
            for (i, a, j, b), v in records:
                self.assertTrue(
                    (i, a, j, b) in edges
                    and i not in sites
                    and j not in sites
                    and v in sites
                )
                self.assertTrue(
                    any(
                        x != y
                        for u, k, t, x in signs
                        if (u, k, t) == (i, a, v)
                        for p, y, r, s in signs
                        if (p, r, s) == (v, j, b)
                    )
                )

    def test_factors(self):
        rows = data("ranks")
        self.assertEqual(len(rows), 15)
        self.assertTrue(all(t[1] is not None for v, q in rows for t in q))
        self.assertEqual(run("ranks", {}), rows)

    def test_suppliers(self):
        for k, expected in zip(["suppliers", "residual"], [892, 4088]):
            q = data(k)
            if k == "residual":
                self.assertEqual(sum(len(v[-1]) for v in q), expected)
            else:
                self.assertEqual(
                    [sum(n for v in arm for _, n in v[-2]) for arm in q], [892, 1727]
                )
                self.assertFalse(any(v[-1] for arm in q for v in arm))

    def test_motion(self):
        from composition.thirtyfive.exchange import earlier, e

        all_rows = earlier("exchange")["rows"]
        for tag, k, b, z, v, opts, logs, minimum in data("exchange"):
            self.assertEqual(z[:3], b)
            self.assertEqual(minimum, min(q["targets"][tag][1][0][0] for q in all_rows))
            if v is None:
                self.assertGreater(2 * minimum, b[2] - 1)
            else:
                self.assertEqual(v[1], 104 if k == 0 else 96)
            for pair in [p for p in (z, v) if p]:
                self.assertEqual(pair[4][-1][:3], pair[5][-1][:3])
                for excess, n, case, path in pair[4:]:
                    case = tuple(case)
                    ref = next(r for r in all_rows if tuple(r["case"]) == case)
                    self.assertEqual(e.travel(case, path)[k] - ref["base"][k], excess)
                    self.assertEqual(len(path), n + 1)
                    self.assertIn(case[3], path)
                    self.assertTrue(
                        e.old.selections(
                            e.old.reading(
                                tag, e.old.spelling(e.graph(case), path, case[2])
                            )
                        )[0]
                    )

    def test_external_controls(self):
        panel = data("founders")
        self.assertEqual(
            (panel["histories"], panel["training"], panel["menus"]), (36, 1025, 1373)
        )
        self.assertEqual(len(panel["rows"]), 30)
        for j, hits, joins in [(0, 89, 2430), (2, 92, 2484)]:
            self.assertEqual(sum(r[2][j][1][4] for r in panel["rows"]), joins)
            self.assertEqual(
                sum(
                    sum(i in plans[j][1][0] for i in truth)
                    for name, truth, plans in panel["rows"]
                ),
                hits,
            )
        self.assertEqual(data("display")["panels"]["optimized"]["support"], 8545)
        for _, q in data("eml"):
            for _, _, (_, _, _, curve) in q:
                self.assertTrue(all(v[1][0] == v[2][0] for v in curve[:-1]))
                self.assertTrue(all(min(t) < 15 for t in curve[-1][-1]))

    def test_remaining_limits(self):
        self.assertEqual(len(data("lifts")), 90)
        self.assertTrue(all(a[0] == b[0] == c[0] for *_, a, b, c in data("lifts")))
        self.assertEqual(len(data("compiler")), 144)
        self.assertTrue(
            all(z[2] == [36, 36] and z[3] is None for z in data("compiler"))
        )
        for t in data("union")["tables"]:
            self.assertEqual(sum(len(r[6]) for r in t["records"] if r[3]), 294)
            self.assertFalse(any(r[7][1] for r in t["records"] if r[3]))
        self.assertTrue(
            all(
                len(a) == len(b)
                and all(x[0] == y[0] and x[1] <= y[1] for x, y in zip(a, b))
                for *_, (a, b) in data("versions")
            )
        )
        self.assertEqual(len(data("rotations")), 52)
        self.assertTrue(all(sum(q[1] for q in t[-1]) == 1 for t in data("rotations")))
        self.assertEqual(data("variations")["front"][-1][0], 33663)
        self.assertTrue(all(not q[-1] for q in data("variations")["front"]))
        self.assertEqual(len(data("fox")["repairs"]), 104)
        self.assertEqual(sum(bool(g[0][2]) for c, u, v, g in data("rival")), 12)

    def test_chart_answers(self):
        projection = get("metasearch_pilot")["projection"]
        banks = {"native": projection["rows"], **projection["controls"]}
        masks = [int(x, 16) for x in projection["masks"]]
        charts = data("meta")
        self.assertEqual(charts.keys(), banks.keys())
        self.assertEqual(len(banks), 5)
        for arm, expected in banks.items():
            (full, rows), (lazy, actual), (_, hybrid) = charts[arm]
            self.assertEqual(len(expected), 308)
            self.assertEqual(rows, actual)
            self.assertEqual(full["joins"], lazy["joins"])
            self.assertLess(lazy["chart_edges"], full["chart_edges"])
            for (mode, box, k, *_), row, alt in zip(
                expected, rows, hybrid, strict=True
            ):
                mask = masks[k]
                self.assertEqual(
                    row[:3], [mode, box, (mask & -mask).bit_length() or None]
                )
                self.assertEqual(alt[:2], [mode, box])
                if mask:
                    self.assertTrue(mask & (1 << (alt[2] - 1)))
                else:
                    self.assertIsNone(alt[2])
        full, lazy, hybrid = charts["native"]
        self.assertEqual([x[0]["chart_edges"] for x in [full, lazy]], [61284, 7304])
        self.assertEqual(
            sum(r[2] != t[2] for r, t in zip(full[1], hybrid[1], strict=True)), 195
        )
