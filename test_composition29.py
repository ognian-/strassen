"""Campaign XXIX. Read the certificates through their public interfaces."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from composition.campaign29 import ARCHIVE, PANELS, render, run
from composition.twentynine import fold, private, rdic
from composition.twentynine.common import old


def data(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


class Campaign29(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(set(PANELS)), 39)
        for key in PANELS:
            self.assertTrue(data(key))

    def test_refill_all_histories(self):
        table = data("fold")
        self.assertEqual([r["bit"] for r in table], list(fold.BITS))
        self.assertEqual(max(r["width"] for r in table), 316)
        self.assertEqual(max(r["lower"] for r in table), 314)
        for r in table:
            b = r["bit"]
            self.assertEqual(len(r["updates"]), r["width"])
            start = {v: i for i, g in enumerate(r["initial"]) for v in g}
            self.assertEqual(set(start), set(range(512)))
            masks = [set(g) for g in r["reach"]]
            self.assertTrue(
                all(all(fold.intersections(g, fold.data()[0])) for g in masks)
            )
            for x, i in start.items():
                self.assertIn(x, masks[i])
                for a, d in product(fold.BITS, repeat=2):
                    y, j = x, i
                    for letter in [b, b, a, d]:
                        y |= letter
                        j = r["updates"][j][fold.BITS.index(letter)]
                        self.assertIn(y, masks[j])

    def test_two_reset_tables(self):
        # Reconstruct the controller without the search, checking full
        # successor containment even for destinations with only one state.
        rows, offers, opt = rdic.engine()
        physical = rdic.reach(rows, offers)
        roles = {}
        for (k, i), bits in physical.items():
            group = roles.setdefault((k, -1), [0, 0, 0])
            for j, b in enumerate(bits):
                group[j] |= b
        for label, keys, size in [
            ("physical", physical, 55362),
            ("roles", roles, 44736),
        ]:
            panel = data("rdic")[label]
            tables = {k: [g] for k, g in keys.items()}
            for k, i, bits, _, why, _, z in panel["splits"]:
                k = tuple(k)
                self.assertEqual(keys[k, i], bits)
                self.assertEqual(len(z), 1 + bool(why))
                if len(z) == 2:
                    self.assertEqual([a | b for a, b in zip(*z)], bits)
                tables[k, i] = z
            self.assertEqual(sum(map(len, tables.values())), size)
            arcs = 0
            for (k, i), blocks in tables.items():
                for block in blocks:
                    r = next(j for j, b in enumerate(block) if b)
                    self.assertTrue(all(b % (1 << opt(k, r)[0]) == 0 for b in block))
                    for x, c, u, v, ts in offers(k):
                        live = [((b >> d) << d) >> c for d, b in zip(ts, block)]
                        if not any(live):
                            continue
                        arcs += 1
                        if u:
                            self.assertEqual(live[0], 0)
                        for y, actual in [(u, live[1:] + [0]), (v, live)]:
                            if y:
                                self.assertTrue(
                                    any(
                                        all(not a & ~b for a, b in zip(actual, h))
                                        for h in tables[y, i]
                                    )
                                )
            self.assertEqual(arcs, panel["counts"]["arcs"])

    def test_weighted_geometric_readouts(self):
        self.assertEqual(private.run({}, ARCHIVE), data("private"))
        for q in data("private"):
            self.assertTrue(all(Fraction(x) > 0 for x in q["area"]))
            self.assertEqual(q["pairs"], 91)
        self.assertEqual(json.loads(render(run("projective", {}))), data("projective"))
        c = data("curves")["counts"]
        self.assertEqual([c[f"reversal/{k}"] for k in range(3)], [418, 392, 4])
        self.assertEqual(c["4/strict_wrong_or_tied"], 0)
        self.assertEqual(c["4/decided"], 989)
        self.assertEqual(c["4/derivative_error"], 0)
        self.assertGreater(c["2/strict_wrong_or_tied"], 0)
        self.assertGreater(c["4/tie_split"], 0)

    def test_jones_independent_counts(self):
        p = data("jones")
        self.assertFalse(any(t["unresolved"] for t in p["results"]))
        rows = [(sum(v), q["edit"], v) for q in p["results"] for v in q["counts"]]
        self.assertEqual(len(rows), 639)
        self.assertEqual({i for n, i, v in rows}, {3})
        winners = [v for n, i, v in rows if n <= 137]
        self.assertEqual(winners, [[1, 37, 1, 0, 0, 4, 74, 5, 15, 0]])
        check = data("recheck")
        self.assertFalse(check["unresolved"])
        self.assertEqual(check["winners"], [p["results"][3]["winner"]])
        for (weights, ok, answers), fees in check["winners"]:
            self.assertTrue(ok)
            for k in (2, 3):
                self.assertEqual(answers[f"{k}/0"][-1], 0)
                self.assertGreater(answers[f"{k}/1"][-1], 0)
            for key, (*prices, excess) in answers.items():
                self.assertEqual(prices[2][0] - prices[0][0] - prices[1][0], excess)
                for cost, perm, ties in prices:
                    self.assertEqual(sorted(perm), list(range(14)))
                    self.assertGreater(ties, 0)

    def test_boundary_physical_schedule(self):
        units = {tuple(int(k == i) for i in range(6)) for k in range(6)}

        def replay(available, steps):
            available = set(map(tuple, available))
            for r, x, y, sign in steps:
                self.assertIn(tuple(x), available)
                self.assertIn(tuple(y), available)
                z = tuple(a + sign * b for a, b in zip(x, y))
                self.assertIn(tuple(r), [z, tuple(-v for v in z)])
                available.add(tuple(r))
            return available

        panel = data("boundary")
        self.assertEqual(sum(panel["hist"].values()), 611712)
        self.assertEqual(sum(q[3] for q in panel["winners"]), 52992)
        for rows, inv, b, n, (carry, pre, post) in panel["winners"]:
            self.assertEqual(len(pre) + len(post), b)
            installed = set(map(tuple, inv + [carry]))
            self.assertTrue(installed <= replay(units, pre))
            self.assertTrue(set(map(tuple, rows)) <= replay(installed, post))

    def test_wires_and_probes(self):
        q = data("search")
        masks = old("probes")["joint"]["keyed"]["minimal"]
        self.assertIn(68, q["mandatory"])
        for z in q["panels"]:
            self.assertTrue(
                all(sum(m >> j & 1 for j in z["panel"]) >= 2 for m in masks)
            )
        self.assertEqual(len(q["rows"]), 19)
        self.assertEqual(len(data("sites")), 63)
        self.assertEqual(
            sum(sum(before) - after[0] for m, before, after in data("sites")), 16
        )
        self.assertEqual(data("wires")["tails"], 1020)
        q = data("channels")["targets"]
        for k, words in q["codes"].items():
            self.assertEqual(len(words), int(k))
            self.assertTrue(
                all((u ^ v).bit_count() >= 3 for u, v in combinations(words, 2))
            )
        self.assertEqual([r[1] for r in q["results"]["action"][2]], [25, 3, 2, 1])

    def test_matrix_limits(self):
        rows = data("matrix")
        self.assertEqual(sum(len(x["passed"]) for x in rows), 581)
        self.assertEqual(sum(not x["passed"] for x in rows), 6)
        self.assertEqual(len(data("supplier")["records"]), 581)
        q = data("triples")
        self.assertEqual(q["coverage"]["open"], 5911115)
        self.assertEqual(sum(v * h for (n, m, d, h), v in q["spaces"]), 144345)
        self.assertFalse(q["small"] or q["hits"])
        self.assertEqual(q["sizes"], {"11": 7599})
        t = data("variations")
        self.assertEqual(t["ranks"], [8, 8])
        self.assertFalse(set(t["top"]) & set(t["alternative"]))

    def test_ownership(self):
        panel = data("ownership")
        self.assertEqual(len(panel["eml"]), 24)
        for e, n, (hold, fresh, *rest) in panel["eml"]:
            self.assertEqual([fresh[i] - hold[i] for i in (0, 1, 2)], [3, 27, -1])
        self.assertEqual(Counter(q[5][0][0] for q in data("returns"))[1600], 17)
        self.assertEqual(max(q[5][-1][0] for q in data("returns")), 1602)
        self.assertEqual(data("steering")["regret"], [[[0, 0], 44424]])

    def test_signed_and_clock_controls(self):
        q = data("signed")
        self.assertEqual([len(q["rows"]), len(q["reports"])], [77, 58])
        for r in q["reports"]:
            for probe, index, branches in r["faults"]:
                self.assertTrue(all(row[-1] == len(index) for row in branches))
        self.assertEqual(data("cones")["clocks"]["uniform"], 2048)
        self.assertEqual(data("cones")["fox"]["upper"][0][0], 13)
        self.assertEqual(data("readings")["marked"]["separators"], [[9, "marked9"]])
        self.assertFalse(data("pascal")["zeros"])
        self.assertEqual(data("knots")["words"]["bills"][-1], [6, 8])
        self.assertEqual(data("knots")["middle"]["lower"], 9723)
