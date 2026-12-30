"""Independent checks for the LVIII motion and restoration certificates."""

import unittest
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod

from composition.fiftyeight import movement as M
from composition.fiftyeight import movement_entry as E
from composition.fiftyeight import movement_frames as F
from composition.fiftyeight import movement_pascal as P
from composition.fiftyeight import movement_prices as R


def data(name=""):
    return M.read("movement" + name, 58)


class MovementTests(unittest.TestCase):
    def test_exact_entrance(self):
        D = data("_entry")["entrance"]
        w, period, rows = D["progressions"][-1]
        self.assertEqual(len(rows), 42)
        self.assertIn(45232429942, [r[0] for r in rows])
        self.assertEqual([r[0] for r in D["offers"]], D["wins"])
        for k0, k, word, P0, M0, v in rows:
            self.assertEqual(pow(3, k, 2**39), v)
            self.assertEqual(pow(3, k + period, 2**39), v)
            self.assertEqual((v * (P0 + 2**22) + M0 - 2**22) % 2**39, 68631 * 2**22)
            for k1 in (k0, k0 + period):
                t, L = E.evolve(w, k1, 39)
                self.assertEqual(t, word)
                self.assertEqual(L[-1], [P0, M0, k1 - k0 + k, 68631])
        for h in (123, 127):
            k = h
            R = 5 * 3**h - 1
            _, steps = E.evolve(w, k, 39)
            for (p, q, y, z), j, b in zip(
                steps, range(1, 23), map(int, w), strict=True
            ):
                c = (b + R) % 2
                k += c - b
                R = (3**c * R + c - 3**k * b) // 2
                self.assertEqual((y, z), (k, R % (1 << (39 - j))))
                self.assertEqual((R + 1 - 3**k) * 2**j, p * 3**k + q)

    def test_calendar(self):
        D = data("_entry")["calendar"]
        self.assertEqual([len(g["optima"]) for g in D], [5, 1, 2])
        self.assertEqual([min(map(len, g["optima"])) for g in D], [6, 6, 6])
        self.assertEqual([p[1] for p in D[1]["missed"]], [2] * 5)
        for j in D:
            for t in j["optima"]:
                self.assertTrue(all(any(x >> i & 1 for i in t) for x in j["minimal"]))
        for cap, n, credit, lower, winner, pages, frozen in data("_entry")["directory"]:
            self.assertLess(frozen, winner)
            self.assertLess(winner, lower)
            self.assertTrue(632 + 40 * n <= cap < 672 + 40 * n)
            self.assertLess(credit, 17986)
            self.assertEqual(len(pages), 10)

    def test_calendar_reuse(self):
        d = data("_entry")["calendar"]
        req = {q for t in d for q in t["minimal"]}
        add = []
        for p in d[0]["optima"]:
            vacant = sorted(set(range(1, 16)) - set(p))
            for k in range(3):
                choices = [
                    x
                    for x in combinations(vacant, k)
                    if all(sum(1 << j for j in (*p, *x)) & e for e in req)
                ]
                if choices:
                    add.append(choices)
                    break
        self.assertEqual(
            add, [[(9,)], [(8,)], [(3, 8), (3, 9), (8, 9)], [(9,)], [(7,)]]
        )

    def test_holes(self):
        n = 4
        jobs = range(n)
        intervals = [set(range(i, k + 1)) for i in jobs for k in range(i, n)]

        def scans(a, b):
            return frozenset(frozenset((i, j)) for i, j in product(a, b) if i != j)

        pairs = [[scans(a, b) for b in intervals] for a in intervals]
        words = {
            tuple(pairs[w[j]][w[i]] for i, j in combinations(jobs, 2))
            for w in product(range(10), repeat=4)
        }
        self.assertEqual(len(words), 8873)
        rows = data()["holes"]
        self.assertEqual(len(words), rows[1][1][-1])
        self.assertEqual(rows[2][1][-2:], [47719, 515007])
        self.assertEqual(rows[2][2][0], 6 * 47719 * 15**3)
        self.assertEqual(rows[2][3][0], 10 * 515007 * 15**2)

    def test_lost_rows(self):
        old = M.read("erased", 57)["ends"]
        for a, b in zip(old, data()["erasures"], strict=True):
            self.assertEqual(b["price"], [2, 3])
            self.assertEqual(len(b["layers"][1][2]), 1)
            self.assertEqual(len(b["layers"][2][3]), 1)
            self.assertFalse(set(b["layers"][1][2]) & set(b["layers"][2][3]))
            for j, u in zip((3, 11), b["single"], strict=True):
                self.assertIn(u, dict(a["free_words"])[j])
            self.assertEqual(b["both"][0], b["layers"][2][3][0])

    def test_checkpoint(self):
        _, (_, D, _) = M.read("chargedcuts")[0][0][3][0]
        self.assertEqual(len(D), 16)
        actual = []
        for k in range(16):
            vals = []
            for i in range(15):
                q = max([D[0], *(D[t] for t in range(i + 1) if t == k)])
                offers = [
                    D[i] - q + max(D[-1] - D[t], D[t - 1] - q if t >= i + 2 else 0)
                    for t in range(i, 16)
                ]
                vals.append(
                    max(
                        min(v for j, v in enumerate(offers) if j not in missing)
                        for missing in combinations(
                            range(len(offers)), min(2, len(offers) - 1)
                        )
                    )
                )
            actual.append(max(vals))
        self.assertEqual(min(actual), 84)
        self.assertEqual(actual[4:7], [108, 86, 84])
        self.assertEqual(actual, [v[0] for v in data()["owners"]["two"]])
        self.assertEqual(M.owners()["minimum"], 112)

    def test_ask(self):
        for v in data()["questions"].values():
            self.assertEqual(
                v,
                [
                    [e, r, 4 * e + 2 * r + 2, 3 * e + r + 2]
                    for e, r in product(range(3), range(2))
                ],
            )
        self.assertEqual(
            M.ballot([(0, 0), (0, 1), (1, 1)]), data()["questions"]["named"]
        )

    def test_frames(self):
        for j in data("_frames")["frame"]["samples"]:
            u, c, s, a, b = map(Fraction, j)
            self.assertEqual(c * c + s * s, 1)
            self.assertEqual(a * b, s * s)
            self.assertEqual(F.axis(u), (c, s))
        for s, h, q, m, n, c, z, l in data("_frames")["signs"]:
            self.assertEqual((s * q + 10 - h) % 49, 0)
            self.assertTrue(m[0] == 0 and m[1] != 0)
            self.assertEqual(int(c is not None), n[0])
            self.assertTrue(l[0] <= l[1] <= l[2])
            if c:
                self.assertEqual(c[0] + 1, c[1])

    def test_prepaid(self):
        from composition.fiftyseven.calibrate import MS

        D = data("_prices")["display"]
        self.assertEqual(
            [r[-1] for r in D["prepaid"]],
            [[True, False, False], [False] * 3, [False] * 3, [True, False, False]],
        )
        # One date with three free activation choices and a fixed reserve.
        q = tuple(tuple((i != j) * 100 * MS for j in range(3)) for i in range(3))
        v = [(*q, (100 * MS,) * 3)]
        self.assertEqual(
            R.policy(v, [(0, 1)], [0, 0], 1, 150), [71 * MS, 100 * MS, 100 * MS]
        )
        self.assertEqual(len(D["excess"]), 8)

    def test_rare(self):
        d = data("_prices")["addresses"]
        s = d["sizes"]
        self.assertEqual(
            d["counts"][:3],
            [comb(97, 6), sum(map(prod, combinations(s, 6))), comb(11, 6)],
        )
        self.assertEqual(min(2 * a + b for a, b, *_ in d["frontier"]), 28)

    def test_phase(self):
        z = data("_pascal")
        self.assertTrue(all(min(t["guards"].values()) > 0 for t in z["cover"]))
        for m, kind in ((27, "H"), (28, "H"), (29, "T"), (30, "T"), (30.75, "T")):
            n, w = map(float, P.proposal(Fraction(m), kind))
            eq, a, b, _ = P.charts(m, n, w, kind)
            self.assertTrue(all(abs(t) < 1e-8 for t in eq[:2]))
            self.assertEqual(eq[4] > 0, m < 30.73)
            if kind == "T":
                self.assertAlmostEqual(12 * b[0] * b[1], (b[0] + b[1]) ** 2)
            else:
                self.assertGreater(12 * a[0] * a[1], (a[0] + a[1]) ** 2)

    def test_paid_walk(self):
        z = data("_walk")
        self.assertEqual(z["lower"], [536, 90228420])
        win = z["all"]
        self.assertEqual(win, z["control"])
        self.assertEqual(z["equal_count"], 4)
        self.assertEqual(win[0], sum(win[1]) * 1000 + win[2] * 48 + win[3])
        self.assertGreater(z["charges"][2][1][4], z["charges"][2][0][4])
        self.assertLess(z["charges"][2][1][2], z["charges"][2][0][2])

    def test_pilot(self):
        z = data("_pilot")
        s = z["stock"]
        self.assertEqual([s["allowance"], len(s["possible"])], [1269, 603])
        w = s["conditional"][-1]
        self.assertEqual(sum(a * n for a, n, b in w), 81)
        self.assertEqual(
            max(sum(a for a, n, b in w if int(b, 16) >> j & 1) for j in range(1669)), 6
        )
        for tip, site, q in z["service"]["service"]:
            self.assertEqual(q["full"], 126 * 105 * 945)
            self.assertTrue(q["tied"] <= q["dated"] <= q["blind"] <= q["full"])

    def test_palette(self):
        d = data("_tail")
        for t in d["runs"]:
            self.assertEqual(t[4:6], [0, 0])
        legal = d["control"]["legal"]
        self.assertEqual(sum(legal[-2:]), comb(572, 2))
        self.assertGreater(len(d["control"]["collision"][1]), 1)
