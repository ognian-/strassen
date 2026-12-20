"""Cross-checks for the eight XXIII digit, union and path lines."""

import json
import unittest
from collections import Counter
from itertools import combinations
from math import comb

from composition.campaign22 import ARCHIVE as PRIOR
from composition.campaign23 import ARCHIVE
from composition.twelve import union as u
from composition.twentythree import digits, exchange, paths, rdic, union


def load(name, archive=ARCHIVE):
    return json.loads((archive / (name + ".json")).read_text())


def positions(m):
    return [i for i in range(m.bit_length()) if m >> i & 1]


def rank(columns):
    piv = {}
    for x in columns:
        while x:
            t = x.bit_length()
            if t not in piv:
                piv[t] = x
                break
            x ^= piv[t]
    return len(piv)


class DigitChecks(unittest.TestCase):
    def test_components(self):
        r = load("faces")["routes"]
        self.assertEqual(len(r["replacements"]), 18166)
        centre, endpoint = r["centre"], r["endpoint"]
        counts = Counter()
        bases = set()
        for a, k, sources in r["replacements"]:
            counts[k] += 1
            for b in sources:
                self.assertNotIn(b, bases)
                bases.add(b)
                # Reconstruct the changed positions independently in low-to-high order.
                t, step = centre, endpoint
                mul = 1
                parts = []
                while t or step:
                    delta = step % b - t % b
                    if delta:
                        parts.append(delta * mul)
                    mul *= b
                    t //= b
                    step //= b
                self.assertEqual(len(parts), 2)
                self.assertEqual(centre + min(parts), a)
        self.assertEqual(len(bases), 19660)
        self.assertEqual([counts[i] for i in range(5)], [x[-1] for x in r["classes"]])

    def test_dual(self):
        r = load("faces")["routes"]
        q = r["proof"]
        rows = [u.observe(r["after_loops"], b)[i] for b, i in q["rows"]]
        v = [sum(x * y for x, y in zip(col, q["dual"])) for col in zip(*rows)]
        self.assertTrue(all(x % 4 == 0 for x in v))
        self.assertEqual(u.parity([x // 4 for x in v]), q["functional"])
        self.assertEqual((q["functional"] & q["separating"]).bit_count() % 2, 1)
        full = [x for b in u.BASES for x in u.observe(r["after_loops"], b)]
        f = u.flags(u.reduce_flags(full))
        self.assertEqual(list(map(len, f)), [21, 21, 22])
        self.assertFalse(any((q["separating"] & x).bit_count() % 2 for x in f[1]))
        for i in range(len(rows)):
            small = u.flags(u.reduce_flags(rows[:i] + rows[i + 1 :]))
            self.assertEqual(rank(small[2] + f[1]), 21)

    def test_signed_mode(self):
        r = load("faces")["harmonic"]
        d = r["demo"]
        self.assertEqual(r["control"], 168)
        self.assertEqual([x["cover"][-1][:3] for x in r["tests"]], [[14, 120, 24], [16, 1, 0]])
        for t in r["tests"]:
            self.assertTrue(all(n == comb(16, k) for k, n, *_ in t["cover"]))

        # An independent product calculation for all continuations of the two words.
        def future(s, bit):
            sign = (-1) ** ((s & 0x111).bit_count())
            return -(1 << 25) * sign * (3 + (-1) ** int(bool(s & bit)))

        edits = [i for i in (0x1000, 0x2000)]
        columns = [[future(i, a) for i in range(1 << 14)] for a in edits]
        self.assertEqual(d["values"], [columns[0][0], columns[1][4096], columns[0][4096]])
        # Walsh inversion with only the recorded differences.
        for s, (x, y) in enumerate(zip(*columns)):
            self.assertEqual(
                (x - y) << 14,
                sum((-1) ** ((s & mask).bit_count()) * (b - a) for mask, a, b in d["modes"]),
            )

    def test_minimum_certificates(self):
        r = load("rdic")
        winners = dict(r["winners"])
        self.assertEqual(len(winners), sum(comb(47, j) for j in range(4)))
        for result, expect in zip(
            r["levels"], [(12, 12, 42, 12), (28, 28, 44, 18), (33, 34, 47, 19)]
        ):
            k = result["k"]
            self.assertEqual(
                tuple(result[q]["mask"].bit_count() for q in ("one", "ties", "all"))
                + (result["positive"].bit_count(),),
                expect,
            )
            classes = {}
            for m, w in winners.items():
                if m.bit_count() > k:
                    continue
                key = m & result["one"]["mask"]
                classes[key] = classes.get(key, w) & w
                if not m & result["positive"]:
                    self.assertTrue(w & 1)
            self.assertTrue(all(classes.values()))
            self.assertEqual(len(classes), result["one"]["states"])
            for i, m in result["one"]["forced"]:
                self.assertEqual(winners[m] & winners[m ^ (1 << i)], 0)
        self.assertEqual(r["physical"]["mask"].bit_count(), 31)
        self.assertTrue(
            all(common == w & winners[e] and common for e, w, c, common in r["physical"]["singles"])
        )
        self.assertEqual(r["physical"]["ledger"][:3], [1048555, 79, 79])

    def test_restoration_then_drop(self):
        r = load("rdic")
        p = rdic.Pricing()
        a, b, proof = r["proofs"]["proof_collision"]
        self.assertEqual(proof, [0])
        self.assertEqual(sum(len(x[3]) for x in r["proofs"]["cases"]), 441)
        for mask, pair in ((a, (2, 4)), (b, (4, 16))):
            prices = p.costs([p.keys[i] for i in positions(mask)])
            self.assertEqual([k for k, x in zip(p.pairs, prices) if x == min(prices)], [pair])
        missing = [x for i, x in enumerate(p.keys) if not r["physical"]["mask"] >> i & 1]
        scores = p.costs(missing)
        self.assertEqual(scores[0], min(scores))

    def test_six_base_menus(self):
        r = load("digits")
        m = r["menu"]
        self.assertEqual(m["tested"], sum(v[-2] for v in m["transitions"]))
        self.assertEqual(m["tested_mass"] + m["remaining_mass"] + m["repeated"], m["actual"])
        self.assertEqual(len(m["strict"]), 3940)
        self.assertEqual(m["tested"] + m["remaining"], comb(428, 6))
        self.assertEqual(r["edits"]["successes"], [576] * 7)
        for _, path in r["edits"]["visits"]:
            self.assertEqual(len(path), 84)
            for i, q in path:
                outcomes = r["edits"]["records"][q][-1]
                for t in outcomes:
                    self.assertEqual(t[0], 1)
                    self.assertEqual(
                        min(t[1:]) == 1, i in (2, 3, 4, 5, 6, 7, 12, 13, 20, 21, 72, 73)
                    )
        p = r["parity"]
        self.assertEqual(p["classes"], sum(q[1] for q in p["masks"]))
        self.assertEqual(p["masks"][0], [0, 8324667, 24728373408])
        self.assertEqual(p["mass"], 37947692567)
        _, bases, _ = next(t for t in p["examples"] if set(t[0]).isdisjoint(m["common"]))
        for loops, f in digits.old.controls():
            matrix = {b: [u.parity(v) for v in u.observe(loops, b)] for b in (*u.BASES, *bases)}
            for subset in [bases, *combinations(bases, 5)]:
                rows = [v for b in (*u.BASES, *subset) for v in matrix[b]]
                self.assertEqual(rank(rows + [f]) == rank(rows), len(subset) == 6)

    def test_edited_incidence(self):
        a = load("union")
        old = load("union", PRIOR)
        self.assertEqual([a["ledger"][f"d{d}_revealed"] for d in (1, 2, 3)], [0, 17, 32])
        for i, packed, checks in a["edited"]:
            width = old["cases"][i][1] - 1
            rows = bytes.fromhex(packed)
            self.assertEqual(len(rows), 1536)
            for d, check in enumerate(checks):
                diag = [0] * 9
                for m in range(256):
                    left, right = rows[6 * m + d], rows[6 * m + d + 3]
                    self.assertLessEqual(left, right)
                    diag[m.bit_count()] += (-1) ** m.bit_count() * (
                        (1 << (width - left)) - (1 << (width - right))
                    )
                self.assertEqual(diag, check[4])
                self.assertEqual(sum(diag), check[3])
                if check[0]:
                    self.assertEqual(check[2], 0)

    def test_source_machine(self):
        a = load("union")
        self.assertTrue(all(x[1] == x[2] == [224, 512] and x[3] == x[4] for i, x in a["clients"]))
        self.assertEqual(len(a["clients"]), 240)
        self.assertEqual(a["ledger"]["clear_queries"], 240 * 256 * 3)
        self.assertEqual(a["ledger"]["duplicate_raw_witnesses"], 12653)
        self.assertEqual(a["ledger"]["duplicate_physical_witnesses"], 8235)
        # One repeated error witness can be triggered by either slot, or by both.
        h = [0] * 256
        h[65] = h[129] = 1
        h[193] = -1
        active, z, phys, k = union.witness_table(h, True, Counter())
        row = [u.zeta(h), [0] * 256, h, z, phys, k, active]
        menu = [([row, row], True)]
        sizes = [[len(x[1]) for x in union.machine(menu, j, Counter())] for j in (3, 4)]
        self.assertEqual(sizes, [[8, 8], [4, 8]])

    def test_geometric_maps(self):
        a = load("paths")
        maps = [[tuple(v) for v in op] for op in a["geometry"]["maps"]]
        paths.verify_maps(maps)
        m = paths.compose(maps[1], maps[0])
        self.assertTrue(all(len(v) == 1 for v in m))
        self.assertEqual(sorted(abs(v[0]) for v in m), list(range(1, 860)))
        for d, w, n, r in a["stages"]:
            x = r["single"][0]
            self.assertEqual(r["single"], [x] * 4)
            self.assertEqual(r["prefix"], [[[x, x], [0, x], [0, x], [0, x]]] * 2)
            if (d, w) == (0, 7):
                self.assertEqual((x, r["harmonic"]), (195, 314))
        self.assertEqual([d["leak"]["prefix"][0][1][0] for d in a["digits"]], [3, 4, 6])

    def test_exchange(self):
        a = load("exchange")
        self.assertEqual(a["workspace"], 9 * 859)
        v, w = (x[2] for x in a["cases"][:2])
        self.assertEqual((v["raw"], v["prefix"], v["error"]), (3, 6, [54, 54, 36]))
        self.assertEqual((v["exchange"], w["exchange"]), (36, 38))
        for _, _, x in a["cases"]:
            self.assertEqual(x["error"][2], 3 * sum(v[2] for v in x["modes"]))
            self.assertLessEqual(x["exchange"], 3 * x["error"][2])
        # Each inverse block is exercised in actual column order.
        ops = [exchange.matrix(op) for op in load("paths")["geometry"]["maps"]]
        r, s, t, z = ops
        p, q, h = ({i - 1 for i in w} for w in a["supports"])
        _, a1 = exchange.experiment(r, s, r, z, p, q)
        _, a2 = exchange.experiment(s, t, z, t, p, h)
        self.assertEqual(a1, a2)
