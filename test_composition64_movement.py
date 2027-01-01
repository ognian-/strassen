"""Independent arithmetic and action checks for the LXIV movement questions."""

import unittest
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations

from composition.sixtyfour import movement_strip as u
from composition.sixtyfour import movement_unpaired as unpaired


def read(name, n=64):
    return u.read("movement_" + name, n)


class Movement(unittest.TestCase):
    def test_strip(self):
        r = read("strip")
        for panel in ("mandatory", "moving"):
            sets = [set(w) for i, x, w in r[panel][2]]
            self.assertEqual(len(sets), 33)
            self.assertTrue(all(not x & y for x, y in combinations(sets, 2)))
            self.assertTrue(all(w.intersection(r["menu"]) for w in sets))
        xx = Q(539633, 531441)
        d = Q(39043, 2657205000)
        self.assertEqual(d, xx - Q("1.0154"))
        lo = Q("1.0107") - d
        z = "0" + "1" * 13
        _x, t, l, h = u.z.library()[z]
        self.assertLessEqual(l, lo)
        self.assertGreaterEqual(h, xx)
        self.assertEqual(t, 7)
        self.assertEqual(u.z.weights(14)[1], 7)
        self.assertEqual(u.z.rivals(lo, xx, z), [])
        self.assertEqual(3**13 * (xx - 1) / 2**14, Q(3, 2))
        self.assertGreater(3**13 * (lo - 1) / 2**14, Q("1.036") + d)
        self.assertFalse(any(l < xx < h for word, m, p, g, l, h in u.m.bank()))
        cells = [(Q(l, 10000), Q(h, 10000)) for l, h in read("fifteen", 62)["cells"]]
        cells = [cells[k] for k in u.KEEP]
        for j, (L, H) in enumerate(cells):
            for i, k, a, b, w, *_ in r["charts"]:
                if i != j:
                    continue
                g = -u.z.old.update(0, 0, w)
                self.assertGreater(
                    (3 ** w.count("1") * Q(a) - g) / 2 ** len(w), cells[k][0] + d
                )
                self.assertLess(
                    (3 ** w.count("1") * Q(b) - g) / 2 ** len(w), cells[k][1] - d
                )
            if j:
                chart = [(Q(a), Q(b)) for i, k, a, b, w, *_ in r["charts"] if i == j]
                self.assertLess(min(a for a, b in chart), L - d)
                self.assertGreater(max(b for a, b in chart), H + d)

    def test_channel(self):
        r = read("strip")
        j, y, values, sizes = r["channel"]["late"]
        self.assertEqual((j, y), (45, 118))
        _, _, a, b, w, *_ = r["charts"][j]
        signals = u.outputs(u.read("observations_digits", 61)["tails"])
        self.assertEqual(sorted(set(signals[y].values())), values)
        sets = [u.offsets(w, a, b, v) for v in values]
        self.assertEqual(list(map(len, sets)), sizes)
        self.assertTrue(all(not g & h for g, h in combinations(sets, 2)))
        self.assertEqual(len(r["channel"]["early"]), 28)
        for i, k, t, z, l, m in r["channel"]["early"]:
            self.assertEqual((t, signals[z][i], signals[z][k]), (45, l, m))
            self.assertFalse(u.offsets(w, a, b, l) & u.offsets(w, a, b, m))
        self.assertEqual(len({pow(9, k, 1 << 15) for k in range(4096)}), 4096)

    def test_bills(self):
        z = read("lengths")
        policy = {(tuple(h), k, b): (w, c) for k, b, w, c, *h in z["used"]}
        for m, rows in z["lengths"].items():
            for d in rows:
                self.assertEqual(len(d), int(m))
                self.assertEqual(sum(16 >> v for v in d), 16)

        @cache
        def check(H, k, b):
            self.assertGreaterEqual(b, 0)
            if not k or len(H) == k:
                return 0
            w, c = policy[H, k, b]
            if w == -1:
                self.assertLessEqual(b, 5)
                coeff = [1] + [0] * k
                for item in H:
                    for j in range(k, 0, -1):
                        coeff[j] += (item >> 4) * coeff[j - 1]
                self.assertEqual(c, coeff[k])
                return c
            i, m = divmod(w % 256, 16)
            q = z["lengths"][str(m)][w // 256]
            self.assertLessEqual(1 + max(q), H[i] & 7)
            r = H[:i] + H[i + 1 :]
            total = sum(check(r, k - 1, b - 1 - v) for v in q)
            if m < H[i] >> 4:
                r = tuple(sorted((*r, H[i] - 16 * m - 1)))
            total += check(r, k, b - 1)
            self.assertEqual(total, c)
            return c

        root = max(policy, key=lambda v: v[2])
        self.assertEqual(check(*root), 460800)
        self.assertEqual(sum(i for k, i in z["bills"]), 185464547)
        self.assertEqual((len(z["tapes"]), z["nonminimal"]), (24, 0))
        self.assertTrue(all(r[4:6] == [29, False] for r in z["tapes"]))

    def test_timing(self):
        z = read("dates")
        for held, delayed, counts in z["order"]:
            self.assertEqual(sum(counts.values()), 16)
        for supplies, rows in z["ledger"]:
            self.assertEqual(min(min(v) for i, j, v in rows), 131)
            self.assertEqual(set.intersection(*map(set, supplies["211"])), {211})
        self.assertEqual(len(z["hidden"]), 156)
        for mode, fee, first, a, b, c in z["hidden"]:
            for j in (0, 1, 3, 4):
                self.assertEqual(a[j], c[j])
                self.assertEqual(b[j], c[j])
        self.assertEqual(z["hidden"][31][5][:5], [84, 84, 0, 81, 81])

    def test_service(self):
        z = read("charges")
        for s, w in [(23, 4512972), (49, 5796176), (50, 6796176), (100, 1839121)]:
            self.assertEqual(z["receipt"]["every"][s - 1][1], 2 * w)
        r = z["decision"]
        self.assertEqual(r["incomplete"] + r["reserve"], 2 * 116820)
        self.assertEqual(r["minimum"][0], [126513, 41])
        self.assertEqual(r["fixed"] - r["full"], 1971)
        for t, h in z["pascal"]["corner"]:
            cnt = Counter()
            for v in range(1 << t):
                cnt[sum((v ^ s).bit_count() <= 1 for s in (0, 2**t - 1))] += 1
            self.assertEqual(cnt, dict(h))

    def test_expanded(self):
        w = read("unpaired")
        self.assertEqual(sum(c for k, c in w["actual"]), 397)
        self.assertEqual(sum(k * c for k, c in w["actual"]), 253)
        self.assertEqual(w["ledger"][-1][2], 2869)
        for line in ([(1,) * 4, (1, 1, 5), 0], [(1, 3), (1, 5), 7]):
            x, y, h = line
            key, _, _, left = unpaired.model((), x, y, h)
            other, _, _, right = unpaired.model((), y, x, h)
            self.assertEqual(key[0], other[0])
            self.assertEqual(left, right)
            self.assertEqual(len(key[1]), sum(x + y) + h)

    def test_roots(self):
        r = read("gaps")
        self.assertEqual(r["skip"], read("join", 63)["tally"][5])
        self.assertEqual(sum([r["skip"], r["tally"][5]]), 25029)
        self.assertFalse(r["lifts"])
        self.assertEqual(r["controls"], read("physical", 60))
        knot = read("rounds")
        self.assertEqual(len(set(knot["prefix"])), 2910)
        self.assertEqual(knot["remaining"], [])
        self.assertEqual(sum(x[2] for x in knot["hit"]), 2910)

    def test_calendar(self):
        r = read("outage")
        self.assertEqual(len(r["all"]) + r["retained"], 650)
        hit = dict(r["all"])
        self.assertTrue(set(hit[4294983684][2]).isdisjoint(hit[7717535748][2]))
        self.assertIn(487, hit[7717535748][0])
        self.assertNotIn(487, hit[7717535748][2])
        self.assertIn([487, *hit[7717535748][2]], r["pressure"])
        self.assertEqual(r["prices"], [245447, 144877, 246822])
        self.assertEqual(
            r["prices"][2] - r["prices"][0], read("third", 63)["late"]["total"]["head"]
        )

    def test_projected_prices(self):
        old = read("third", 63)["lower"]["selected"]
        values = Counter()
        groups = set()
        self.assertEqual(sum(d * w for i, w, d, x in old), 164)
        for j in range(1669):
            chosen = tuple((i, w) for i, w, d, x in old if int(x, 16) >> j & 1)
            price = sum(w for i, w in chosen)
            values[price] += 1
            if price >= 8:
                groups.add(chosen)
        self.assertEqual(max(values), 12)
        self.assertEqual(sum(v for k, v in values.items() if k >= 8), 457)
        r = read("prices")
        self.assertEqual(r["groups"], len(groups))
        self.assertEqual(r["stats"], [3661, 126, 11275, 0, 0])

    def test_bad_gain(self):
        p = read("gate")
        self.assertEqual(len(p["left"]), 1746)
        self.assertEqual(p["forbidden"][9], 2910)
        self.assertNotIn(9, p["choices"])
        self.assertEqual(read("reopen")["bases"], 1254)
        sample = read("nineteen", 61)["lower"]["receipts"]
        self.assertEqual(len(sample), 8)
        for w in sample:
            q = w["seen"]
            pair = w["free"]
            self.assertEqual(len(set(q + pair)), 7)
            for x, y in (pair, pair[::-1]):
                self.assertEqual(set(q + pair) - set((q + [x, y])[-5:]), set(q[:2]))
                for i, j in (q[:2], q[:2][::-1]):
                    word = q + [x, y, i, j]
                    for t in range(4):
                        self.assertEqual(len(set(word[t : t + 5])), 5)
                        self.assertEqual(word[t + 5] in word[t : t + 5], False)

    def test_force(self):
        r = read("force")
        for w, pair, ratio, j, cases in r["fixtures"]:
            self.assertEqual(ratio[j - 1], ratio[j + 2])
            self.assertEqual([x[-1] for x in cases], [31, 127])
            for s, init, T, sw, sw2, n in cases:
                self.assertEqual(init[2:], [1] * 8)
                self.assertEqual(
                    T, [a * b % 13 for a, b in zip(init, ratio[:10], strict=True)]
                )
                self.assertLessEqual(sw, s)
                self.assertLess(sw2, s)
                self.assertEqual(T[-1], ratio[9])

    def test_pairs(self):
        r = read("pairs")
        self.assertEqual(len(r["first"]["lost"]), 496)
        self.assertEqual([row[:3] for row in r["four"]], [[0, 384, 384], [3, 112, 112]])
        self.assertTrue(all(not row[-1]["lost"] for row in r["four"]))
        self.assertEqual(len(r["first"]["cleared"][0][2]), 1250)
        self.assertEqual(
            set(r["first"]["lost"]) | set(r["first"]["cleared"][0][2]), set(range(1746))
        )
