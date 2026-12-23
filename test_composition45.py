"""Campaign XLV regression and independent certificate checks at repository root."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb

from composition.campaign45 import ARCHIVE, PANELS, run
from composition.fortyfive.common import get, past
from composition.fortyfive.pilots.verify import box, inside


def data(name):
    return get(name, ARCHIVE)


class Campaign45(unittest.TestCase):
    def test_records(self):
        for p in PANELS:
            self.assertTrue(data(p), p)
        for p in ["jets", "chiral", "wires", "boxes4", "slopes", "learning", "marks"]:
            self.assertEqual(json.loads(json.dumps(run(p, {}))), data(p), p)

    def test_geometry(self):
        z = data("check")
        self.assertEqual(
            (len(z["certificates"]), z["obstructions"]), (402, [[5, 6], [6, 5], [6, 6]])
        )
        a = data("origin")
        self.assertEqual(
            Counter(t[0] for t in a["forced"]), {1: 36, 2: 14, 3: 7, 4: 4, 5: 1}
        )
        self.assertEqual(
            [x[:2] for x in a["flexible"]],
            [[1, 37], [2, 16], [3, 10], [4, 8], [5, 6], [6, 6]],
        )
        q = data("geometry")
        self.assertTrue(all(x == y for x, y, z in q["charts"]["decisions"]))
        self.assertEqual(sum(x != z for x, y, z in q["charts"]["decisions"]), 3)
        self.assertTrue(all(min(map(Fraction, x)) > 0 for x in q["proofs"]))
        A, B, C, D = map(box, [(0, 0), (1, 0), (1, 2), (0, 2)])
        for m in (3, 27, 729):
            k = m // 2
            self.assertGreater(inside(A, box((8 * m + k, k)), C, B), 0)
            self.assertGreater(inside(A, C, box((k, 16 * m + k)), D), 0)

    def test_physical_schedule(self):
        from composition.fortyfour.compiler import c

        r = data("replay")["program"]
        ops = {i: {abs(x), abs(y)} for i, (_, x, y) in enumerate(r["ops"], 19)}
        for w in data("shared")["orders"]:
            order = w["order"]
            c.replay(r, order)
            for cap, (bill, opening, masks) in zip([14, 15], w["results"], strict=True):
                left = set(ops)
                computed = set(range(1, 19))
                previous = set()
                costs = []
                for gate, mask in zip([*order, 0], masks, strict=True):
                    live = computed & set(map(abs, r["outputs"])).union(
                        *(ops[i] for i in left)
                    )
                    absent = {j for j in range(mask.bit_length()) if mask >> j & 1}
                    self.assertLessEqual(len(live), 17)
                    self.assertTrue(absent <= live)
                    self.assertEqual(len(absent), max(0, len(live) - cap))
                    self.assertTrue(ops.get(gate, set()) <= computed - absent)
                    costs.append((len(absent), len(absent - previous)))
                    previous = absent
                    if gate:
                        computed.add(gate)
                        left.remove(gate)
                self.assertEqual(list(map(sum, zip(*costs))), [bill, opening])
        z = data("third")
        self.assertEqual(len(z["cases"]), 1952)
        R = [p for n, m, p in z["records"].values() if p]
        self.assertEqual(len(R), 1114)
        self.assertEqual([min(t[-1][k] for t in R) for k in (1, 2, 3)], [54, 26, 81])
        self.assertEqual(sum(t[-1][-1] == 81 for t in R), 1)
        for r in R:
            self.assertGreaterEqual(r[-1][3], sum(r[-1][1:3]))
            self.assertTrue(all(u[k] <= r[-1][k] for u in r for k in [1, 2, 3]))
        f = data("flags")
        merged = {i for _, k, h in f["rows"] if k in f["cover"] for i in h}
        self.assertEqual(sum(1 << i for i in merged), f["joint"])
        self.assertEqual(len(merged), 17)
        self.assertEqual(f["wide"], f["joint"])
        live = dict(f["live"])
        self.assertEqual(set(live), set(range(1, 67)))
        self.assertEqual(max(m.bit_count() for m in live.values()), 15)
        self.assertEqual(live[21] | live[22], f["joint"])
        self.assertTrue(all(m & ~f["joint"] == 0 for m in live.values()))
        missed = Counter(
            row
            for i, (row, _, _) in enumerate(z["summary"]["misses"])
            if i not in merged
        )
        self.assertEqual(missed, {1874: 2, 1879: 3, 1880: 3})

    def test_duals(self):
        z = data("large")["total"]
        self.assertEqual(
            (z["states"], z["moves"], z["zero_residual"], z["shorter"]),
            (4068145, 59524956, 0, 159),
        )
        self.assertEqual(sum(len(x) for x in data("large")["short"].values()), 159)
        self.assertEqual(data("splits")["new"], 0)
        costs = Counter()
        for i, a, n, lower, forced, tests, bills, steps, log in data("duals"):
            costs[len(tests)] += 1
            self.assertEqual(lower, len(tests))
            self.assertEqual(bills[-1], 0)
            v, terms = next(
                (v, t[-1]) for j, k, v, move, t in get("lift") if (i, a) == (j, k)
            )

            def value(t, w):
                x, y = w[(a + 1) % 3], w[(a + 2) % 3]
                return (
                    sum(
                        (t >> (9 * b + c)) & 1
                        for b, c in product(range(9), repeat=2)
                        if x >> b & 1 and y >> c & 1
                    )
                    % 2
                )

            for t in tests:
                self.assertEqual(
                    sum(value(t, w) for w in terms if w[a] & (v & -v)) % 2, 1
                )
            self.assertTrue(
                any(all(not value(t, w) for w in terms[:-1]) for t in tests)
            )
        self.assertEqual(costs, {2: 5, 3: 1})

    def test_incidence(self):
        z = data("incidences")
        self.assertEqual(
            z["critical"], ["-3", "-2", "-1/2", "-1/3", "1/3", "1/2", "2", "3"]
        )
        counts = Counter()
        for rel, m, results in z["results"]:
            counts[m, tuple(max(len(r[i][1]) for r in results) for i in range(2))] += 1
            for row in results:
                for _, matching in row:
                    self.assertTrue(
                        all(len(set(c)) == len(matching) for c in zip(*matching))
                    )
        self.assertEqual(counts, {(1, (2, 2)): 14, (1, (3, 2)): 2, (2, (4, 4)): 15})
        for _, basis, pairs in data("transport")["failures"]:
            columns = [a for a, b in pairs]
            self.assertTrue(all(a ^ b in {0, *basis} for a, b in pairs))
            if len(columns) == 7:
                self.assertEqual(
                    {a ^ b for a, b in combinations(columns, 2)}, set(columns)
                )

    def test_walsh_and_boxes(self):
        z = data("prices")
        self.assertEqual(sum(n for k, n in z["hist"]), 576)
        self.assertTrue(all(c < d for (c, d, _), n in z["hist"]))
        for (c, d), (p, q, pair, triple) in z["examples"]:
            for (terms, gap), size in [(pair, 3), (triple, 1)]:
                self.assertEqual(len(gap), size)
                for i, j in product(range(4), repeat=2):
                    value = sum(t[4 * i + j] for t in terms) + sum(
                        x for u, v, x in gap if (u, v) == (i, j)
                    )
                    self.assertEqual(value, (-1) ** ((i & j).bit_count()))
        b = data("boxes4")
        self.assertEqual(
            sum(v for _, v in b["rejected"]), sum(comb(64, j) for j in range(4))
        )
        self.assertEqual(
            sorted(b["singletons"] + b["corrections"]),
            sorted(
                16 * (2 * i + j) + 4 * (2 * j + k) + 2 * i + k
                for i, j, k in product(range(2), repeat=3)
            ),
        )
        d = data("displacement")
        w = d["best"][2]
        self.assertEqual(sorted(w), list(range(74)))
        self.assertLessEqual(max(abs(i - j) for i, j in enumerate(w)), 2)
        self.assertEqual(d["best"][1] + sum(a > b for a, b in combinations(w, 2)), 111)

    def test_rival(self):
        r = data("rival")
        self.assertEqual([k for k, t, z in r["final"] if t], [23])
        self.assertEqual([t for t, q in r["steps"] if q[1]][0], 66148)
        self.assertTrue(all(q[1] for t, q in r["steps"] if t >= 66148))
        self.assertFalse(any(q[1] for q in r["fits"][-1][-1]))

        def follow(z, s, d):
            total = d
            for i in range(d):
                z = 3 * z + s
                while z % 2 == 0:
                    z //= 2
                    total += 1
            return z, total

        for sign, group in zip([-1, 1], r["edges"]):
            for x, y, a, b, h, k in group:
                for t in [0, 1, 71, 10001]:
                    u, v = x + t * h, y + t * k
                    self.assertEqual((u % 18, v % 54), (x % 18, y % 54))
                    self.assertEqual(follow(u, sign, 2)[0], follow(v, sign, 1)[0])
                    self.assertEqual(
                        (follow(u, sign, 11)[1], follow(v, sign, 10)[1]), (a, b)
                    )

    def test_transfer(self):
        rows = dict(data("smooth"))
        self.assertEqual(
            rows[19][0][3][-1], {"training": 706, "rule": [[[2, 7, 7], 11]]}
        )
        for i, records in rows.items():
            for cap in records:
                self.assertEqual(cap[3][5], int(i == 19))
                self.assertEqual(cap[3][3], cap[4][3])
                self.assertGreater(cap[4][1], cap[3][1])
        for x in data("exchange"):
            k = x[1]
            record = x[-1][17 if k == 0 else 20]
            feasible = [(c, z[:3]) for c, z in record[5] if z]
            expected = (320, [320, 624, 56]) if k == 0 else (292, [292, 580, 58])
            self.assertEqual(feasible[0], expected)
        groups = [
            [[set(q[1]) for q in t["trees"]] for t in past(43, "pins").values()],
            [[set(q[1]) for q in t] for t in get("pins")["trees"]],
        ]
        for family, (_, _, take), n in zip(
            [*groups, sum(groups, [])], data("pins")["limits"], [8, 7, 13], strict=True
        ):
            self.assertEqual(len(set(take)), n)
            for x in take:
                for panel in family:
                    observed = [frozenset(s.intersection(take) - {x}) for s in panel]
                    self.assertEqual(len(set(observed)), len(panel))
        for _, n, z in data("pins")["substitutions"]:
            self.assertEqual(n, 3)
            seen = set()
            for j, (test, new, private) in enumerate(z[-1]):
                self.assertTrue(not seen.intersection(new))
                self.assertLessEqual(j + len(new), 83)
                self.assertEqual(len(private), max(0, len(new) - 1))
                seen.update(new)
            self.assertTrue(set(range(83, 224)) <= seen)

    def test_policies(self):
        for _, _, _, _, _, trials in data("clocks"):
            self.assertEqual([r[0] for r in trials], [16, 64, 256, 0])
            self.assertTrue(all(r[3] == 0 for r in trials))
        bounds = [Fraction(t[3]) for t in data("fox")["log"]]
        self.assertEqual(sorted(bounds, reverse=True), bounds)
        self.assertEqual(len(data("fox")["ties"]), 24)
        for tag, radius, groups, rows in data("search"):
            for n, c, edit, counts, winners in rows:
                for z in winners:
                    if z:
                        self.assertEqual([z[-1].count(i) for i in range(3)], z[2])
                        self.assertEqual(len(z[-1]), n)
        self.assertTrue(all(a == b for _, _, _, a, b, _ in data("knots")))
        self.assertEqual(
            [sum(t) for t in zip(*([x[0] for x in r[-1]] for r in data("meta")))],
            [163036, 161046, 157688],
        )


if __name__ == "__main__":
    unittest.main()
