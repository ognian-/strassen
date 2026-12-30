"""Independent small certificates for changes to a priced history."""

import unittest
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product

from composition.fiftyseven import movement as M
from composition.fiftyseven import movement_calendar as C
from composition.fiftyseven import movement_gap as G
from composition.fiftyseven import movement_pascal as F
from composition.fiftyseven import movement_tips as T


class MovementTests(unittest.TestCase):
    def test_holes(self):
        for n in (3, 4):
            seq = range(n)
            slots = [set(range(i, j + 1)) for i in seq for j in range(i, n)]

            def possible(rows, seq=seq):
                return frozenset(
                    frozenset(set(seq) - set(p))
                    for p in permutations(seq, len(rows))
                    if all(a in q for a, q in zip(p, rows, strict=True))
                )

            kinds = Counter()
            languages = set()
            for words in product(slots, repeat=n - 1):
                holes = possible(words)
                columns = tuple(
                    possible(words[:i] + words[i + 1 :]) for i in range(len(words))
                )
                if (holes, columns) not in languages:
                    kinds[len(holes) - 1] += 1
                    languages.add((holes, columns))
            self.assertEqual(kinds[-1], G.dead(n))
            for g in range(n):
                self.assertEqual(kinds[g], G.alive(n, g))
        data = M.read("movement_gap", 57)
        q = data["gaps"][-1]
        self.assertEqual(q["D"], 433475096747034228)
        self.assertLess(q["lookup"][1], q["lookup"][0])
        self.assertGreater(q["installed_suffix"][1], q["installed_suffix"][0])
        self.assertEqual(data["two"], [G.tiny(3), G.tiny(4)])

    def test_contact_and_calendar(self):
        data = M.read("movement_calendar", 57)
        for k, r, i in ((24946, 64535, 1), (7026, 68631, 0)):
            w, _s, _t, d, _sign = next(
                q for q in data["sharp"][i]["words"] if q[-1] >= 0
            )
            p = 3**k
            h = data["sharp"][i]
            z = int(Q(h["h"]) * p) + p - 1 + h["offset"]
            self.assertEqual(z % 131072, r)
            m = k
            for b in map(int, w):
                c = (z ^ b) & 1
                m += c - b
                a = 3**m
                z = (3**c * z + c - b * a) // 2
                self.assertLessEqual(a, 250 * (z + 1 - a))
                self.assertLessEqual(100 * (z + 1 - a), 545 * a)
            self.assertEqual(k - m, d)
            self.assertTrue(a <= z + 1 - a and 5 * (z + 1 - a) <= 9 * a)
        self.assertEqual(C.floor_drop(10, 8, C.RATE), 4)
        self.assertEqual(C.floor_drop(16, 13, C.RATE), 6)
        for m in range(1, 8):
            self.assertEqual(
                C.weights(m), [C.M.spaced.walk(i, m)[-1][1] for i in range(2**m)]
            )

    def test_cut_calendar(self):
        d = M.read("movement_calendar", 57)
        rates = d["date"]
        self.assertEqual([len(x) for x in rates["policies"]], [6] * 5)
        self.assertEqual(rates["missed"], 13)
        for cap, mode, pay, built_and_service, build, vis, hits, keys in d["directory"][
            "rows"
        ]:
            self.assertEqual(build + vis + pay * hits, built_and_service)
            self.assertLessEqual(5 * len(keys) * 8 + 1368, cap)
        self.assertEqual(min(t[3] for t in d["directory"]["rows"]), 234403)

    def test_slab(self):
        data = M.read("movement_pascal", 57)
        self.assertGreater(min(data["guards"].values()), 0)
        for m in (Q("17.65"), Q("20"), Q("27")):
            n, w = F.point(m)
            self.assertIsNotNone(F.slab(m, Q(1, 2000)))
            X = [float(t) for t in (m, n, w)]
            E = F.J.active(*X, "E")
            H = F.J.active(*X, "H")
            self.assertGreater(H["opposite"], 0)
            self.assertLess(abs(E["root"]) + abs(H["root"]), 1.0e-10)
            R, S = H["U"][2:4]
            P = H["U"][1]
            r, s = F.J.alpha(R), F.J.alpha(S)
            a, b = E["A"][1], H["B"][1]
            for i in (1, 2, 3):
                z = b + (a - b) * i / 4
                left = (z - r) * (s - z) * F.J.test(F.J.other(z, R), F.J.other(z, S), P)
                right = F.J.test(r, s, P) * (z - b) * (a - z)
                self.assertGreater(left, 0)
                self.assertAlmostEqual(left, right, places=13)

    def test_stock(self):
        d = M.read("movement_tips", 57)
        q = d["stock"]
        self.assertGreater(q["lower"], 16 * 2304)
        self.assertLessEqual(len(q["order"]), 19)
        self.assertEqual(len(q["programs"]), 650)
        self.assertEqual(sum(m for _, m in q["new_keys"]), 650 * 649)
        self.assertEqual(q["depths"][-1][0], 5)
        for j in q["order"]:
            self.assertTrue(int(q["private"][str(j)], 16) >> j & 1)

    def test_join(self):
        # Check the Fitch join against every assignment of the two
        # internal signs on a three-leaf tree, one column at a time.
        for a, b, c in product((1, 2), repeat=3):
            values = Counter()
            z = 4
            for u, v in product((1, 2), repeat=2):
                k = (u != a) + (u != b) + (u != v) + (v != c)
                values[k, v] += 1
                z = min(z, k)
            actual = T.join(T.join(((a,), 0), ((b,), 0)), ((c,), 0))
            self.assertEqual(actual, ((sum(v for v in (1, 2) if values[z, v]),), z))

    def test_physical(self):
        d = M.read("movement_walk", 57)
        p = M.read("stopnames")
        self.assertEqual(sum(p["patterns"]), 116820)
        self.assertEqual(p["patterns"][-1], 371)
        self.assertEqual(p["patterns"][3] + p["patterns"][7], 2300)
        self.assertEqual(M.read("stoplists")["studies"][1]["tuples"], 2300)
        self.assertEqual(M.read("stopwork")["prices"][1][2][-1][8], [9189173, 5135904])
        self.assertEqual(d["prices"][0] - d["prices"][1], 306)
        self.assertEqual(d["winner"], 2)
        self.assertEqual(d["held"][0][0] - d["held"][2][0], 31)
        self.assertEqual(d["prices"][2] - d["prices"][1], 234)
        self.assertEqual(len({tuple(v[1:]) for v in d["total"]}), 1)

    def test_exchange(self):
        d = M.read("movement", 57)
        a = d["actions"]
        self.assertEqual(a["cut"], list(range(151, 157)))
        self.assertEqual(a["destination"], 181)
        self.assertEqual(
            a["private"], [[k, min(6, 97 - k), min(3, 97 - k)] for k in range(98)]
        )
        self.assertEqual(a["train_to_tail"], [6, 0])
        self.assertEqual(
            d["knots"]["exposures"], [[1, [1152, 1152]], [2, [1152, 1152]]]
        )
        for r in d["transfer"]["rosters"]:
            self.assertEqual(min(row[-1] for row in r["paths"]), 109)
        for _, _, charged, _, base, public, late, enough in d["display"]["exit"]:
            self.assertEqual(charged, base < 5201 * 2000000)
            self.assertLessEqual(max(public), late)
            self.assertFalse(enough)

    def test_calendar_controls(self):
        from composition.fiftyfour.levels import direct

        old = M.read("hysteresis")
        d = M.read("macroblocks")
        traces = d["seventy"] + old["delay_seventy"] + old["seventy"]
        for q in traces:
            self.assertEqual(direct(q["word"]), q["levels"])
        self.assertEqual(d["seventy"][0]["levels"][:3], [62, 63, 64])
        self.assertEqual(
            old["old_ninetyfour"], M.read("movement_calendar", 57)["date"]["guards"]
        )
        bands = M.read("seam")
        self.assertEqual(
            [x["excluded"] for x in bands["clipped"]],
            [[4000, 4008, 4010]] * 2 + [[4000]] * 2,
        )
        for i in (0, 2):
            lo, hi = bands["pressure"][i : i + 2]
            self.assertEqual((lo[0], hi[0]), (70, 94))
            self.assertLess(lo[3][1], hi[2][0])

    def test_saturated(self):
        d = M.read("movement_bridge", 57)
        q = M.read("movement", 57)["transfer"]["rosters"]
        self.assertEqual(d["minimum"], 111)
        for out, roster in zip(d["charges"], q, strict=True):
            for costs, earlier in zip(out, roster["paths"], strict=True):
                self.assertEqual([x - earlier[-2] for x in costs], [3, 3, 4])
