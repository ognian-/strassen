"""Independent finite checks on the global Campaign XXVII panels."""

import json

import unittest
from collections import Counter
from functools import cache
from itertools import combinations, product
from math import gcd
from fractions import Fraction

from composition.campaign27 import ARCHIVE, PANELS
from composition.twentyseven.common import get as prior, XXIV
from composition import knot_pilot as braid, planar_pilot as planar
from composition.twentysix.knots import proof, decode
from composition.twentysix.reliable import correct
from composition.twentyseven import (
    probes,
    dispatch,
    resplit,
    search,
    steering,
    execution,
    primes,
)
from composition.twentytwo.steering import tensor


@cache
def get(name):
    return prior(name, ARCHIVE)


@cache
def lift(word):
    return braid.matrix(
        "".join(dict(x="aa", y="bb", X="AA", Y="BB", z=braid.Z)[s] for s in word)
    )


class Knot(unittest.TestCase):
    def test_collision_words(self):
        k = get("knots")
        words = k["actions"]
        self.assertEqual(Counter(map(len, words)), {2: 8, 4: 44, 6: 196, 8: 768})
        matrices = list(map(braid.matrix, words))
        self.assertEqual(len(set(matrices)), len(words))
        for table in (k["lower"]["collisions"], get("reliable")["bad"]):
            for indices, x, y, answers in table:
                u, v = lift(x), lift(y)
                self.assertNotEqual(u, v)
                probes = [matrices[i] for i in indices]
                for h in (u, v):
                    self.assertEqual(list(braid.observe(h, probes)), answers)
        self.assertFalse(k["lower"]["remaining"])
        self.assertFalse(get("reliable")["remaining"])
        self.assertEqual(get("reliable")["rounds"][-1][3], 0)

    def test_decoder(self):
        z = get("knots")
        for r, price in zip(
            z["suspect"] + z["extended"], (14, 14, 18, 22, 28, 36), strict=True
        ):
            self.assertEqual(sum(map(len, r["panel"])), price)
            matrices = list(map(braid.matrix, r["panel"]))
            for t, cert in r["proofs"]:
                m = [matrices[i] for i in t]
                self.assertEqual(proof(m), cert)
                x = lift("zyxxxyXYYXYxyxxx")
                self.assertEqual(decode(braid.observe(x, m), m), x)
        m = [braid.matrix(w) for w in z["extended"][0]["panel"]]
        for t in combinations(m, 5):
            for i, b in product(range(5), [-3, 0, 1, 7, 10**40 + 1]):
                obs = list(braid.observe(x, t))
                obs[i] = b
                self.assertEqual(correct(obs, t), x)

    def test_odd(self):
        for r, d, w in zip(get("odd"), (3, 25, 252), (5, 103, 1950), strict=True):
            n = r["n"]
            a = planar.loop_rows(n)
            self.assertEqual((r["unit"]["bill"], r["travel"]["bill"]), (d, w))
            self.assertTrue(
                all(a[i][j] == 1 for i, j in combinations(r["triangle"], 2))
            )
            stars = [
                i
                for i in r["middle"]
                if planar.dyck(planar.trees(n)[i]).startswith("()")
            ]
            self.assertEqual(len(stars), r["unit"]["inner"][0])
            self.assertTrue(all(a[i][j] > 1 for i, j in combinations(stars, 2)))
            for model in ("unit", "travel"):
                panel = set(r[model]["panel"])
                self.assertTrue(
                    all(
                        i in panel or j in panel
                        for i, row in enumerate(a)
                        for j, v in enumerate(row)
                        if v == 1
                    )
                )


class Policies(unittest.TestCase):
    def test_exact_pops(self):
        q = get("probes")
        self.assertEqual(
            sum(t["totals"][0] for k, t in q.items() if k != "joint"), 36802
        )
        self.assertEqual(
            q["joint"]["unit"][0],
            [["rotation_only", 68, 128, 2, 1], ["rotation_only", 128, 68, 2, 1]],
        )
        for key, z in q.items():
            for kind in ("pops", "keyed"):
                v = z[kind]
                for name in ("unit", "priced"):
                    self.assertTrue(
                        all(
                            any(x >> i & 1 for i in v[name]["panel"])
                            for x in v["minimal"]
                        )
                    )
        self.assertEqual(
            [
                (q["joint"][x]["unit"]["bill"], q["joint"][x]["priced"]["bill"])
                for x in ("pops", "keyed")
            ],
            [(84, 534), (85, 534)],
        )
        # A tiny non-bipartite demand and a non-pair demand.
        u = [3, 6, 5, 28]
        for c in ([1] * 5, [3, 1, 2, 3, 4]):
            best = min(
                sum(x for i, x in enumerate(c) if m >> i & 1)
                for m in range(32)
                if all(r & m for r in u)
            )
            self.assertEqual(probes.certificate(u, c, {0, 2})["bill"], best)

    def test_hidden_signal(self):
        q = get("fold")
        self.assertEqual(q["control"], [273, 482])
        self.assertEqual([r[2] for r in q["partitions"]], [512] * 8 + [326])
        opts = prior("dispatch", XXIV)["cells"]
        for t in q["tables"]:
            owner = {x: i for i, g in enumerate(t["groups"]) for x in g}
            for x, i in owner.items():
                self.assertTrue(
                    all(v and v & row[x] == v for row, v in zip(opts, t["answers"][i]))
                )
                for b in range(9):
                    if x & t["bit"] or 1 << b == t["bit"]:
                        self.assertEqual(t["transitions"][i][b], owner[x | 1 << b])

    def test_disclosure(self):
        q = get("dispatch")
        self.assertEqual([r[2:4] for r in q["common"]], [[2, 16], [4, 1], [5, 2]])
        cells = prior("dispatch", XXIV)["cells"]
        old = prior("dispatch")
        for demand, _, count, _, sig, groups in q["common"]:
            self.assertEqual(sum(sig), 1023)
            self.assertEqual(sum(x.bit_count() for x in sig), 10)
            for x, classes in groups:
                depth = old["rows"][x][2]
                for group in classes:
                    self.assertLessEqual(
                        len(dispatch.groups([[r[j] for j in group] for r in cells])),
                        2**depth,
                    )

    def test_machines(self):
        p = get("targets")["universal"]
        for k, r in p.items():
            self.assertEqual(r["depth0"]["active"], 0)
            for v in r.values():
                seen = {}
                for j, ((_, msg), a) in enumerate(zip(v["states"], v["arcs"])):
                    sig = msg, tuple((tuple(label), v["minimal"][i]) for label, i in a)
                    self.assertEqual(seen.setdefault(v["minimal"][j], sig), sig)
                self.assertEqual(len(set(seen.values())), v["rounds"][-1])
        self.assertEqual(p["action"]["depth1"]["address"], [25, 5])
        self.assertEqual(p["action"]["exact"]["rounds"][-1], 101)

    def test_lifts(self):
        p = get("paired")
        prices = get("lifts")["prices"]
        for f, y, ties in prices:
            x = Fraction(f)
            self.assertEqual(Fraction(y), min(209 + 24 * x, 227 + 6 * x, 239))
            self.assertEqual(
                sum(min(a * x + b for a, b, *_ in r["prices"]) for r in p), Fraction(y)
            )
            for r, t in zip(p, ties):
                for i in t:
                    sel, bill, edits, det = r["prices"][i]
                    self.assertEqual(
                        len(edits) + sum(e[2].bit_count() for e in edits), bill
                    )
                    self.assertTrue(all(gcd(v, 256 * 81) == 1 for v in det))
        chosen = [r["prices"][ids[0]] for r, ids in zip(p, prices[0][2])]
        self.assertEqual(
            [sum(len(t[2]) for t in chosen), sum(t[0] for t in chosen)], [62, 24]
        )

    def test_transport(self):
        p = get("transport")
        self.assertEqual(p["controls"], [345, 49])
        self.assertEqual(
            Counter(len(v["classes"]) for k, v in p["results"]), {2: 9, 3: 1, 4: 1}
        )
        for _, t in p["results"]:
            self.assertEqual(
                t["fee"],
                sum(x.bit_count() + y.bit_count() for ids, w, x, y in t["classes"]),
            )
            rows = [x for ids, *_ in t["classes"] for x in ids]
            self.assertEqual(len(set(rows)), len(rows))


class Matrix(unittest.TestCase):
    def test_exchange(self):
        for i in range(3):
            q = [[1, 1, 1], [2, 2, 2], [4, 4, 4]]
            q[1][i] = 1
            v = list(resplit.changes(q))
            self.assertEqual(len(v), 3)
            self.assertTrue(all(tensor(x) == tensor(q) for t, x in v))
        s = get("resplit")
        self.assertFalse(s["hits"] or get("shorter")["hits"])
        self.assertEqual(sum(n for k, n in s["sizes"]), 32199)
        self.assertEqual(len(get("shorter")["records"]), 1379)

    def test_mixed(self):
        # Flatten two binary slices onto the remaining two-vector.
        products = {
            sum(
                (x >> i & 1) * (y >> j & 1) * z << (4 * i + 2 * j)
                for i, j in product(range(2), repeat=2)
            )
            for x, y, z in product((1, 2, 3), repeat=3)
        }
        ranks = {0: 0}
        for j in range(1, 4):
            for m in set(ranks):
                for v in products:
                    ranks.setdefault(v ^ m, j)
        self.assertEqual(len(ranks), 256)
        for c, a, b in product(range(4), repeat=3):
            self.assertEqual(
                ranks[c + 4 * a + 16 * b],
                int(bool(a)) + int(bool(b)) + int(c not in (0, a, b, a ^ b)),
            )

    def test_graph(self):
        v = [(0, 0), (1, 0), (2, 0), (0, 1)]
        e = list(zip(v, v[1:]))
        self.assertEqual(search.paths(v, e), [15])
        self.assertEqual(search.paths(v, e + [(v[0], v[2])]), [13])
        w = get("search")
        self.assertEqual(
            [sum(r[i] for r in w["records"]) for i in (3, 4, 5, 6)],
            [103968, 50, 636679, 9502],
        )
        for _, _, d, _, _, _, _, q, _ in w["records"]:
            self.assertLessEqual(len(q), d)
            self.assertEqual(sum(q).bit_count(), sum(x.bit_count() for x in q))

    def test_bases(self):
        s = get("matrix")
        for tab, total, wins in [(s[:31], 3024, 74), (s[31:], 8951, 16)]:
            self.assertEqual(sum(len(r) for k, m, r in tab), total)
            self.assertEqual(sum(v[3] for k, m, r in tab for v in r), wins)
        z = get("retained")["records"]
        self.assertEqual(len(z), 164)
        self.assertEqual(len({(k, v[0]) for k, v, j in z if not j}), 103)

    def test_ledger(self):
        z = get("ledger")
        self.assertEqual((z["open8"], z["new9"], z["open9"]), (1043, 2713, 5916182))
        self.assertEqual(sum(map(len, z["sampled_open9"].values())), 5211)
        self.assertEqual(sum(v[0] for v in get("check").values()), 103968)
        self.assertEqual(sum(v[0] for v in get("outer")["replays"].values()), 20573)


class Geometry(unittest.TestCase):
    def test_cz(self):
        s = get("square")
        self.assertEqual(s["interval"], [44, 56])
        self.assertEqual(
            {int(k): v for k, v in s["union"].items()}, {10: 1008, 12: 10080, 13: 2520}
        )
        self.assertEqual(max(int(k) for k in s["cap"]), 6)
        for x, y, z, neg in s["exceptional"]:
            self.assertNotEqual(y, z)
            self.assertEqual(
                neg,
                [
                    j
                    for j in range(8)
                    if (y & j).bit_count() % 2 and (z & j).bit_count() % 2
                ],
            )
        self.assertTrue(all(len(r[-1]) == 2 for r in s["exceptional"]))

    def test_rotations(self):
        rows = get("rotations")
        self.assertEqual(len(rows), 16)
        self.assertEqual(sum(len(v["rows"]) for v in rows), 384)
        self.assertTrue(
            all(
                low is None or high <= low
                for v in rows
                for k, high, j, low in v["rows"]
            )
        )
        q = get("angles")
        self.assertEqual([len(t["mandatory"]) for t in q], [0, 106, 69])
        self.assertEqual(
            [sum(n for (x, y), n in t["counts"] if x != y) for t in q], [0, 352, 79]
        )

    def test_boxes(self):
        z = get("boxes")
        self.assertEqual(z["control"], 17824528)
        self.assertEqual(len(z["rows"]), 84)
        for r in z["rows"]:
            self.assertEqual((r[8]["peak"], len(r[9])), (1600, 9))
            self.assertGreater(r[5], 0)
            self.assertEqual(r[7], r[6][-1][0] - r[6][0][0])


class Prices(unittest.TestCase):
    def test_sizes(self):
        s = get("variations")
        self.assertEqual((s["count"], s["cheaper"]), (8002, 7418))
        self.assertEqual([len(set(r)) for r in s["exact"]], [355, 352])
        self.assertEqual([r["increment"] for r in s["ranks"]], [360, 360])
        self.assertEqual(s["costs"]["32"], 8)
        self.assertEqual(sum(s["costs"].values()), 360)
        for fee, lo, hi, shift in s["heights"].values():
            self.assertLessEqual(lo, hi)
            for x in lo, hi:
                self.assertEqual(x.bit_length() + shift, fee)
        self.assertEqual(
            s["heights"]["32"][0], max(v[0] for v in s["heights"].values())
        )
        self.assertLess(s["ordinary_bits"], s["heights"]["4"][0])

    def test_shared_counts(self):
        s = get("representations")
        self.assertEqual([n for n, w in s["controls"]], [461, 431])
        self.assertEqual([128 + sum(w) for n, w in s["controls"]], [461, 431])
        self.assertEqual([len(t["saved"]) for t in get("coupled")], [4, 1, 0])
        self.assertEqual(
            [r[4:] for r in get("refine")], [[1, 0]] * 3 + [[12, 1], [1, 0]]
        )
        for name, closed in [
            ("integral", get("residual")),
            ("strong", get("last")["records"]),
        ]:
            expected = [
                (r["z"], j) for r in get(name) for j, t in enumerate(r["remaining"])
            ]
            self.assertEqual([(z, j) for z, j, n, c in closed], expected)
            self.assertTrue(all(n > 20000 for z, j, n, c in closed))
        self.assertFalse(get("last")["trials"])

    def test_shears(self):
        s = get("compiler")
        self.assertFalse(s["ties"] or s["doubles"])
        self.assertEqual(sum(n for k, n in s["hist"]), 155520)
        self.assertEqual(
            sum(n for (m, b, lower, d), n in s["hist"] if lower <= b), 23040
        )
        self.assertEqual(get("order")["stalled"], {"1": 23040})
        self.assertEqual(sum(n for k, n in get("order")["control"]), 2592)

    def test_jones_minimum(self):
        for rows, final, cap in (
            (get("domains"), get("finish"), 303),
            (get("boundary")["tests"], get("boundary")["result"], 304),
        ):
            expected = []
            seen = set()
            for block in rows:
                z = block["z"]
                seen.add((z, block["k"]))
                for i, j, *tail in block["remaining"]:
                    self.assertEqual(j % 3, block["k"])
                    self.assertLess(i, block["width"])
                    self.assertLess(j // 3, block["ix"])
                    expected.append([z, i, j, cap - z])
            self.assertEqual(seen, set(product(range(3, 6), range(3))))
            self.assertEqual([r[:4] for r in final], expected)
            self.assertTrue(all(r[4] > 0 for r in final))
            self.assertEqual(sum(len(r) > 6 for r in final), cap - 303)
        p = get("equality")
        self.assertEqual(
            [[w[1], w[4], w[8]] for w, valid, r in p["trials"]],
            [[92, 36, 34], [93, 35, 34], [94, 35, 33]],
        )
        for w, valid, results in p["trials"]:
            self.assertEqual((sum(w), w[0], w[6], valid), (303, 3, 0, True))
            for key, excess in zip(("2/0", "3/0", "2/1", "3/1"), (0, 0, 43318, 301)):
                a, b, c, v = results[key]
                self.assertEqual((c[0] - a[0] - b[0], v), (excess, excess))

    def test_fibres(self):
        s = get("fibres")
        self.assertEqual(len(s["rows"]), 960)
        for k, r, *_, v in s["rows"]:
            if r == 8:
                self.assertEqual(v[:4] * 3, v)
        for name, labels in s["labels"].items():
            obs = [
                (i, j) for i, j in combinations(range(12), 2) if labels[i] != labels[j]
            ]
            panel = s["profiles"][name]
            self.assertEqual(len(obs), panel["obligations"])
            good = [
                (c, t)
                for t, (*_, c, v) in enumerate(s["rows"])
                if all(v[i] != v[j] for i, j in obs)
            ]
            self.assertEqual(sum(panel["counts"].values()), len(good))
            price, js = panel["minimum"]
            self.assertEqual(price, min(c for c, t in good))
            self.assertIn((price, js[0]), good)
            self.assertLess(price, 2 * min(r[6] for r in s["rows"]))

    def test_undo(self):
        rows = get("comparisons")["rows"]
        self.assertEqual(len(rows), 64)
        repeats = [r for r in rows if r[3] >= 0]
        self.assertEqual(len(repeats), 40)
        for n, k, i, j, work, choices, opt in repeats:
            self.assertEqual(opt, next(t[-1] for t in rows if t[:3] == [n, k, j]))
            self.assertEqual(
                [x[1] for x in choices],
                [min(work[3], u + 1) for u in (256, 4097, 7681)],
            )
        self.assertEqual(
            [sum(t[4][j] for t in repeats) for j in (5, 6)], [198400, 1540224]
        )

    def test_evictions(self):
        s = get("steering")
        self.assertEqual(len(s["prices"]), 44424)
        for _, plan, expected in s["examples"].values():
            n, (first, trace) = steering.spill(plan, record=True)
            self.assertEqual([n, [first, trace]], expected)
            self.assertEqual(
                n, len(first) + sum(len(b) + len(c) for a, b, c, m in trace)
            )
            self.assertTrue(all(len(m) <= 17 for a, b, c, m in trace))
            self.assertEqual(trace[-1][-1], [])
        for r in get("horizon")["decisions"]:
            self.assertEqual(r[4], r[6])
            self.assertFalse(any(r[6]))
            self.assertEqual([r[5][2] + (h - 1) * r[5][3] for h in range(18, 25)], r[7])
        fixed = s["front"]["late/fixed"]
        self.assertEqual(
            [fixed[k]["counts"]["misses"] for k in ("old", "trained", "peak")],
            [896, 548, 2352],
        )

    def test_unknown_end(self):
        e = get("execution")
        for k, r in e["results"].items():
            for j, h in enumerate([None, *range(18, 25)]):
                total = list(
                    map(
                        sum,
                        zip(
                            *(
                                execution.score(x, e["policies"][k], h or x["end"])
                                for x in e["streams"]
                            )
                        ),
                    )
                )
                self.assertEqual(r[j], total)
            if k.endswith("/1") and not k.startswith("protected/"):
                self.assertTrue(set(range(17, 24)) <= set(e["policies"][k]))
        self.assertEqual(
            [sum(t[2] for t in e["results"][k][1:]) for k in ("1/1/0", "1/1/1")], [9, 0]
        )

    def test_switch(self):
        s = get("primes")
        self.assertEqual(s["prior"], [3, 4, 2, 4, 3, 1, 3, 1])
        for a in get("windows"):
            t = s["fitted"][str(a["degree"])]
            self.assertEqual((t["count"], t["ties"]), (15 * 15 * 513, 1))
            traced = primes.replay(a, t["best"][2])
            self.assertIn(json.loads(json.dumps(traced)), t["fresh"])
            self.assertEqual(traced["overlap"], 0)
            # Same integers, two orders. With overlap removed, running
            # through the suffix visits each integer exactly once.
            r = primes.replay(a, [0, 1, 100])
            self.assertEqual(r["overlap"], 100)
            pts = r["points"]
            self.assertEqual(
                r["area"], sum((v[0] - u[0]) * u[3] for u, v in zip(pts, pts[1:]))
            )
            self.assertEqual(r["worst"], max(t[3] for t in pts))


class Inventory(unittest.TestCase):
    def test_register(self):
        self.assertEqual(len(PANELS), len(set(PANELS)))
        self.assertEqual(
            {q.name for q in ARCHIVE.glob("*.json")},
            {name + tail for name in PANELS for tail in (".json", "-seconds.json")},
        )
        for name in PANELS:
            self.assertGreater(prior(name + "-seconds", ARCHIVE)["total"], 0)
            self.assertTrue(prior(name, ARCHIVE))


if __name__ == "__main__":
    unittest.main()
