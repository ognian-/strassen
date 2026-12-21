"""Replay the XXXI certificates without repeating the large optimizations."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb

from composition.campaign31 import ARCHIVE, PANELS, render, run
from composition.thirty.fold import BITS, good
from composition.thirtyone.attachments import features, held, options, spine
from composition.thirtyone.common import earlier, old
from composition.thirtyone.fox import extra, f, project
from composition.thirtyone.marks import m, replay
from composition.thirtyone.net import check
from composition.thirtyone.saturation import prove
from composition.thirtyone.walsh import w
from composition.twentyeight.steering import live, verify
from composition.twentynine.rdic import base


def data(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


class Campaign31(unittest.TestCase):
    def test_inventory(self):
        names = {x.stem for x in ARCHIVE.glob("*.json")}
        self.assertEqual(names, set(PANELS) | {"persistence_pilot"})
        for n in PANELS:
            self.assertEqual(
                (ARCHIVE / (n + ".json")).read_text(), render(data(n)) + "\n", n
            )

    def test_static_tables(self):
        before = {r["bit"]: r for r in earlier("fold")}
        after = {r[0]: r for r in data("fold")}
        for b, width in zip(
            BITS, [298, 309, 316, 292, 312, 298, 312, 315, 309], strict=True
        ):
            z = after.get(b)
            if z:
                self.assertEqual(z[2:4], [width, width])
                self.assertTrue(all(u["lower"] >= width for u in z[5]))
                if z[5]:
                    x = {2: 415, 4: 431, 256: 494}[b]
                    self.assertGreaterEqual(before[b]["omit"], width)
                    for trial in z[5]:
                        self.assertEqual(
                            json.loads(json.dumps(prove(b, x, trial["flags"]))), trial
                        )
            table = (z and z[6]) or before[b]
            starts = {x: j for j, g in enumerate(table["initial"]) for x in g}
            self.assertEqual(len(table["updates"]), width)
            self.assertEqual(len(starts), 512)
            self.assertTrue(all(good(tuple(g)) for g in table["reach"]))
            for x, i in starts.items():
                for e, h in product(BITS, repeat=2):
                    y = x
                    slot = i
                    for letter in (b, b, e, h):
                        slot = table["updates"][slot][BITS.index(letter)]
                        y |= letter
                        self.assertIn(y, table["reach"][slot])

    def test_fox(self):
        a = data("net")
        self.assertEqual(a["hist"], [[[17] * 3, 19], [[20] * 3, 2], [[21] * 3, 7294]])
        self.assertEqual(sum(r[1] for r in a["hist"]), comb(22, 4))
        self.assertEqual(set(a["mandatory"]), {0, 2, 3, 6, 11, 15, 16})
        M = f.bank() + extra(a["rows"])
        planes = [v["plane"] for v in f.get("fox", f.XXV)["planes"]]
        for cut, r, q, proof in a["deflated"]:
            rows = [u for j, u in enumerate(M) if j not in cut]
            self.assertTrue(all(not sum(x * y for x, y in zip(row, q)) for row in rows))
            self.assertEqual(check(rows, 1000003), r)
            self.assertEqual(project(q, planes), proof)
        self.assertEqual(len(data("pencil")["deflated"]), 22)
        for t in data("fox"):
            self.assertEqual(sum(n for k, n in t["hist"]), comb(18 + len(t["rows"]), 4))
            self.assertTrue(all(p for _, p in t["rays"]))

    def test_wires(self):
        r = data("ranks")
        self.assertEqual(r["trace"], -2)
        for a, b, c in r["rank4"]:
            self.assertTrue(
                all(bool(a & j) + bool(b & j) == bool(c & j) for j in (1, 2, 4))
            )
        self.assertEqual(sum(r["control"]["partners"][1].values()), 7350)
        self.assertEqual(len(r["pairs"]), 6)
        self.assertEqual(r["control"]["control"], [44, 56])
        self.assertEqual(data("ranks"), json.loads(render(run("ranks", {}))))

    def test_join(self):
        a = data("attachments")
        for (k, t, arms), base0 in zip(
            a["results"], old("attachments")["cuts"], strict=True
        ):
            self.assertEqual(len(arms[0]["rows"]), len(base0["rows"]))
            for r in arms:
                d, L = r["cut"]
                self.assertLessEqual(d + L, base0["clock"])
                self.assertEqual(len(set(n for n, v, j in r["rows"])), len(r["rows"]))
                for n, v, j in r["rows"]:
                    path = spine(n)
                    self.assertTrue(n % 6 == 3 and 0 < n < 6 * 3**t)
                    self.assertEqual((list(path)[k], path[v], path[1]), (v, d, d + L))
                frames = held([v for n, v, j in r["rows"]], L)
                self.assertEqual([len(set(x)) for x in frames], r["curve"])
                for e, g in enumerate(frames):
                    self.assertLessEqual(
                        max(Counter(g).values()) * 3 ** (e + 1), 4 ** (e + 1)
                    )
        z = a["results"][-2][2][-1]
        self.assertEqual([len(z["rows"]), z["cut"], z["half"]], [560, [40, 77], 153])
        forecast = a["forecast"]
        self.assertEqual(len({x for r in forecast["rows"] for x in r[2]}), 2018 * 16)
        self.assertEqual(len(forecast["fits"]), 18)
        lifted = a["results"][-2][2][1]
        self.assertEqual([len(lifted["rows"]), lifted["cut"]], [123, [40, 82]])
        shared = 0
        for n, v, j in lifted["rows"]:
            choices = [
                (x, t) for d, x, t in options(v, 11, 203 - 82, 6 * 3**17) if d == 40
            ]
            self.assertIn((n, j), choices)
            self.assertIn(j, (-1, 10))
            shared += any(0 <= t < 10 for _, t in choices)
        self.assertGreater(shared, 0)
        self.assertEqual([n for n, _ in a["paired"]], [82, 437])
        for _, cohorts in a["paired"]:
            for cohort, control, topo, short, target in cohorts:
                frames = held(cohort, 34)
                self.assertEqual(features(frames[:18]), (control, topo, short))
                self.assertEqual(len(set(frames[34])), target)
        for model, split, n, fee, errors in forecast["fits"]:
            self.assertEqual(sum(abs(y - z) for _, _, y, z in errors), fee)
            self.assertTrue(all(h % 3 == split for h, *_ in errors))

    def test_forecast(self):
        # For one query per combination of model and fold, independently
        # replay the integer distances and original-order tie break.
        a = data("attachments")["forecast"]
        for model, split, n, fee, errors in a["fits"]:

            def vector(r):
                return (
                    r[3]
                    + (r[4] if model in (1, 3, 4, 5) else [])
                    + (r[6] if model in (2, 3, 5) else [])
                    + (r[7] if model >= 4 else [])
                )

            train = [(vector(r), r[5]) for r in a["rows"] if r[0] % 3 != split]
            test = next(r for r in a["rows"] if r[0] % 3 == split)
            q = vector(test)
            scales = [
                max(1, max(g) - min(g))
                for g in zip(*(v for v, y in train), strict=True)
            ]

            def dist(t):
                return sum(
                    (1000 * abs(x - y) // d) ** 2
                    for x, y, d in zip(q, t[0], scales, strict=True)
                )

            self.assertEqual(len(errors), n)
            self.assertEqual(
                errors[0],
                [
                    test[0],
                    test[2][0],
                    5 * test[5],
                    sum(z for v, z in sorted(train, key=dist)[:5]),
                ],
            )

    def test_shared_fault(self):
        a = data("packing")
        self.assertEqual(len(a["rows"]) + a["free"], 1890)
        self.assertEqual(
            [max(v[j] for v, n in a["joint_totals"]) for j in range(3)], [17, 16, 15]
        )
        for (i, u, trees), (j, v, banks) in zip(a["rows"], a["joint"], strict=True):
            self.assertEqual(i, j)
            self.assertEqual(
                v, [max(g[0] for g in row) for row in zip(*banks, strict=True)]
            )
            for t, bank in zip(trees, banks, strict=True):
                for cap, ((cost, _, _), (joint, sites)) in enumerate(
                    zip(t, bank, strict=True)
                ):
                    self.assertLessEqual(len(sites), cap)
                    self.assertLessEqual(joint, cost)
        self.assertEqual(a, json.loads(render(run("packing", {}))))

    def test_bars(self):
        a = data("joint")
        for r, levels in zip(a["walsh"], [[], [2, 3], [], [3, 4]], strict=True):
            first = list(map(min, zip(*r["times"])))
            observed = []
            for h, pairs, n, faces, betti, full in r["counts"]:
                if not n:
                    continue
                observed.append(h)
                self.assertEqual((pairs, n, betti), (3, 1, [1, 0]))
                i, j, k, x, y, z = faces[0]
                groups = [
                    {u for u, row in enumerate(r["times"]) if row[v] <= first[v] + h}
                    for v in (i, j, k)
                ]
                for v, (p, q) in zip((x, y, z), ((0, 1), (1, 2), (0, 2))):
                    self.assertIn(v, groups[p] & groups[q])
                self.assertFalse(set.intersection(*groups))
                self.assertEqual(full, 0)
            self.assertEqual(observed, levels)
        self.assertEqual(a["eml"], [[35, 0], [36, 24], [37, 48]])

    def test_controllers(self):
        a = data("rdic")
        self.assertEqual(a["control"], [55342, 44725])
        for r, v in zip(a["tied"], [55687, 44931]):
            self.assertEqual(r["width"], v)
            self.assertEqual(r["observations"] + r["counts"]["lower_extra"], v)
            self.assertEqual(
                sum(len(y[4]) - 1 for y in r["blocks"]), r["counts"]["lower_extra"]
            )
            for k, i, bits, conflict, blocks, n in r["blocks"]:
                for j, u in enumerate(bits):
                    self.assertEqual(
                        set(base.positions(u)),
                        {t for g in blocks for t in base.positions(g[j])},
                    )
            z = r["restricted"]
            self.assertEqual(len(set(map(tuple, z[4]))), 3)
            self.assertEqual(len(set(map(tuple, z[-1]))), 1)
        self.assertTrue(
            all(not z["failed"] and z["trials"] == 16178 for z in data("union"))
        )
        for tag in ("relaxed", "literal"):
            self.assertTrue(
                all(
                    sum(arms) == 1023 and len(arms) == cnt
                    for demand, cnt, w, t, arms, h in data("disclosure")["dispatch"][
                        tag
                    ]
                )
            )

    def test_disclosure(self):
        z = data("disclosure")
        a = z["dispatch"]
        self.assertEqual(len(a["contents"]), a["hold"])
        self.assertEqual(a["hold"], 273)
        self.assertTrue(all(good(tuple(g)) for g in a["contents"]))
        self.assertEqual(set().union(*a["groups"]), set(range(512)))
        for j, g in enumerate(a["groups"]):
            self.assertLessEqual(set(g), set(a["contents"][j]))
            for bit, i in zip(BITS, a["updates"][j], strict=True):
                self.assertLessEqual({x | bit for x in g}, set(a["contents"][i]))
        for i, k, n, clique, colors in z["harmonics"]:
            self.assertEqual(n, max(1, len(set(dict(colors).values()))))
            self.assertGreaterEqual(n, len(clique))
            if n == 15:
                self.assertEqual(len(clique), n)
        self.assertEqual(max(t[2] for t in z["harmonics"]), 15)

    def test_suppliers(self):
        a = data("coupled")
        self.assertEqual(len(a), 374)
        self.assertEqual(
            Counter(m.bit_count() if m >= 0 else -1 for *_, m, h in a),
            {1: 316, 2: 9, 3: 12, -1: 37},
        )
        for tag, i, basis_mask, (slot, h, y, j, z), mask, side in a:
            self.assertTrue(mask < 0 or (side in range(3) and not (mask >> slot) & 1))
            self.assertLess(h, j)
        self.assertEqual(a, json.loads(render(run("coupled", {}))))

    def test_word_cuts(self):
        a = data("knots")
        u = a["words"]
        self.assertEqual(
            Counter(r[1] for r in u["rows"]), {None: 6752, 18: 544, 16: 493, 14: 14}
        )
        self.assertEqual(u["best"][0], 14)
        self.assertEqual(u["witness"]["prefix"], [u["words"][j] for j in u["best"][1]])
        b = a["cycles"]
        self.assertEqual(b["bound"] + len(b["cuts"]), 11893)
        self.assertEqual(
            len({j for row in b["cuts"] for j in row[:2]}), 2 * len(b["cuts"])
        )

    def test_transforms(self):
        r = data("schedules")
        self.assertEqual(sum(n for _, n in r["hist"]), 52992)
        peak, i, pos, plan = r["example"]
        verify(plan)
        self.assertEqual(live(plan), peak)
        self.assertEqual(peak, 18)
        self.assertEqual(data("joint"), json.loads(render(run("joint", {}))))
        for record, panel in zip(w.examples(), data("walsh"), strict=True):
            self.assertEqual(panel["live"], sum(t[1] for t in panel["classes"]))
            a, *_, v = record["mixed"]
            charges, n, block, j = panel["classes"][0]
            z = w.x.Program(16)
            z.ops = record["ops"][: a - 17] + block + record["ops"][v - 16 :]
            z.outputs = record["outputs"]
            z.check()
            new = dict(record, ops=z.ops, ledger=z.ledger())
            self.assertEqual(
                charges, [w.charge.old.prev.program(new, k, False) for k in (0, 8)]
            )
            schedule = w.charge.schedule("shared", new, True)
            self.assertEqual(
                (schedule["price"], schedule["order"]), (21, panel["orders"][j])
            )
        self.assertEqual(sum(z[2] for z in data("returns")), 5259)
        self.assertEqual(sum(r[4] > a[0] for r, a in data("rotations")), 288)
        self.assertEqual(data("eml"), json.loads(render(run("eml", {}))))

    def test_acquisitions(self):
        r = data("variations")
        ctrl = old("variations")
        self.assertEqual(sum(z for k, z in r["hist"]), ctrl["count"])
        self.assertEqual(
            sum(z * k for k, z in r["hist"]),
            sum(n * v for i, n, v in ctrl["occurrences"]),
        )
        self.assertEqual(len(ctrl["occurrences"]), 66)
        self.assertTrue(all(set(r["reserves"]) & set(t) for i, t in r["repairs"]))
        self.assertEqual(r["bill"], 33610)
        a = data("clocks")
        self.assertEqual(
            max(range(3), key=lambda j: Fraction(a["marks"]["worst"][j][0])),
            a["marks"]["choice"],
        )
        self.assertEqual(len(a["marks"]["rows"]), 21)
        self.assertEqual(a, json.loads(render(run("clocks", {}))))
        for design in ("four", "fox"):
            sweep = a[design]["sweep"]
            self.assertEqual(
                next(row[0] for row in sweep if row[1] == 4 and row[2]), "1/15"
            )
            row = next(row for row in sweep if row[:2] == ["1/12", 6])
            i, j, k, x, y, z = row[4][0]
            self.assertEqual((x | y | z).bit_count(), 7)
            self.assertLessEqual(
                max((x | y).bit_count(), (x | z).bit_count(), (y | z).bit_count()), 6
            )
        for r in data("angles"):
            self.assertTrue(all(2 in v and 1 not in v for *_, v in r["clauses"]))
            self.assertTrue(all(gap == 1 for (_, _, k, gap), n in r["tally"] if k == 3))
        self.assertEqual(
            sum(
                n
                for v in data("pascal")["erased"]
                for (r, y), n in v["counts"]
                if r == 13
            ),
            192,
        )

    def test_retention(self):
        _, games = m.prepare()
        controls = old("marks")
        for i, d, s, prices in data("marks"):
            if s == 1 and d == controls[i][0]:
                self.assertEqual([p[1] for p in prices], [p[1] for p in controls[i][1]])
            for fee, (prior, cost, word) in enumerate(prices):
                self.assertEqual(replay(games[i], d, fee, word, s), cost)
        self.assertEqual(len(data("sensors")["damaged"]), 407)

    def test_frontiers(self):
        f0 = data("fourth")
        self.assertEqual(
            [f0["coverage"]["sample"], f0["starts"], f0["sizes"], f0["hits"]],
            [7762, 908, {"11": 1576}, []],
        )
        self.assertTrue(all(not r[-1] for r in data("matrix")["scan"]))
        self.assertEqual(len(data("matrix")["slots"]), 581)
        self.assertTrue(
            all(
                not r["unresolved"] and not r["counts"]
                for r in data("jones")["results"]
            )
        )
        a = data("policies")
        self.assertEqual(sum(y for d, q, r, y, s in a["traversal"]), 5)
        self.assertTrue(all(len(r[3]) == 7 for r in a["execution"]["results"]))
        self.assertEqual(len(data("windows")), 8)
        self.assertEqual(len(data("knots")["cycles"]["cuts"]), 437)
        readers = data("optics")["optical"]
        self.assertEqual(len(readers["menu"]), 114)
        self.assertEqual(readers["safe"][0], 51)
        self.assertEqual(readers["five"][0], [99])
        self.assertEqual(readers["four"], 0)
        self.assertEqual(readers["conditional"][0], 17)
        self.assertEqual(len(data("versions")), 32)
        self.assertTrue(all(z[3][0] == z[4][0] == z[5][0] for z in data("dictionary")))
        self.assertEqual(sum(w["front"][-1][1] for k, w in data("transport")), 268)
        self.assertEqual([x[2] for x in data("travel")], [89, 549])


if __name__ == "__main__":
    unittest.main()
