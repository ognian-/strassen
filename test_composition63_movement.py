"""Independent certificate checks for the nine movement studies."""

import json
import unittest
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "artifacts"


def data(tag, n=63):
    return json.loads((ROOT / f"campaign{n}" / f"movement_{tag}.json").read_text())


def parity(x, n):
    s = ""
    for _ in range(n):
        s += str(x & 1)
        x = ((3 * x + 1) if x & 1 else x) // 2
    return s


class Movement(unittest.TestCase):
    def test_strict_atlas(self):
        new, old = data("words"), data("fifteen", 62)
        W = set(new["words"])
        self.assertEqual(len(W), 34)
        for i, (a, b) in enumerate(old["cells"]):
            upto = Q(a, 10000)
            for s, t, x, y, u, _, _, rank in new["charts"]:
                if s != i:
                    continue
                l, r = Q(x), Q(y)
                self.assertTrue(l < upto < r)
                upto = r
                self.assertIn(u, W)
                for v in u:
                    l, r = [(3 * k if v == "1" else k - 1) / 2 for k in (l, r)]
                self.assertTrue(
                    old["cells"][t][0] < 10000 * l < 10000 * r < old["cells"][t][1]
                )
                for z in rank:
                    self.assertEqual(u.count("1") - parity(z, len(u)).count("1"), 6)
            self.assertGreater(upto, Q(b, 10000))
        for row, p in zip(new["samples"], old["entries"], strict=True):
            n = row["n"]
            self.assertTrue(all(u in W for u, c, t in row["trail"]))
            x = row["X"]
            y = (x + 5) * pow(3, row["K"], 1 << n) - 1
            self.assertEqual(
                parity(x, n), p["entry"] + "".join(u for u, c, t in row["trail"])
            )
            self.assertEqual(
                parity(y, n)[len(p["entry"]) :], "".join(c for u, c, t in row["trail"])
            )
        masks = Counter()
        for i, (m, _) in enumerate(new["lessons"]):
            self.assertTrue(W.intersection(m))
            for u in m:
                masks[u] |= 1 << i

        @cache
        def optimum(q):
            if not q:
                return 0
            first = q & -q
            return 1 + min(optimum(q & ~v) for v in masks.values() if first & v)

        self.assertEqual(optimum((1 << len(new["lessons"])) - 1), len(W))
        self.assertLess(16 * Q(new["dilution"]), 1)
        J = {i for i, v in enumerate(new["after_deletion"]) if not v}
        self.assertEqual(J, {1, 3, 6, 10, 11, 19})
        sub = [r for r in new["charts"] if r[0] in J]
        self.assertEqual({r[1] for r in sub}, J)
        self.assertEqual(
            (len(sub), len({r[4] for r in sub}), sum(len(r[-1]) for r in sub)),
            (47, 33, 467),
        )
        keep = sum(1 << j for j, (m, (i, h)) in enumerate(new["lessons"]) if i in J)
        self.assertEqual((keep.bit_count(), optimum(keep)), (40, 29))

    def test_money(self):
        d = data("sales")
        D = {(tuple(h), k, b): (w, c) for k, b, w, c, *h in d["used"]}

        @cache
        def visit(h, k, b):
            self.assertGreaterEqual(b, 0)
            if not k:
                return 1, 0
            if len(h) == k:
                self.assertLessEqual(sum(((v >> 4) - 1).bit_length() for v in h), b)
                total = 1
                for x in h:
                    total *= x >> 4
                return total, 0
            w, c = D[h, k, b]
            if w == -1:
                self.assertEqual((k, b, c), (1, 5, 25))
                self.assertEqual(sum(v >> 4 for v in h), 25)
                self.assertTrue(all((v & 7) < 5 for v in h))
                return c, c
            i, m = divmod(w, 16)
            x = h[i]
            q = 1 + (m - 1).bit_length()
            self.assertTrue(1 <= m <= x >> 4 and q <= x & 7)
            r = h[:i] + h[i + 1 :]
            neg = tuple(sorted((*r, x - 16 * m - 1))) if m < x >> 4 else r
            u, v = visit(r, k - 1, b - q)
            y, z = visit(neg, k, b - 1)
            self.assertEqual(c, m * v + z)
            return m * u + y, c

        h = tuple(
            16 * v + (3 if v == 4 else 4 if v <= 10 else 5) + 8 * (i == 8)
            for i, v in enumerate((4, 5, 7, 8, 9, 9, 9, 10, 10, 11, 15))
        )
        self.assertEqual(visit(h, 6, 29), (185464547, 2112000))
        self.assertEqual(len(d["tapes"]), 24)
        self.assertTrue(all(q[4:6] == [29, False] for q in d["tapes"]))

    def test_contact_and_display(self):
        d = data("contact")

        @cache
        def true(seq, n):
            if len(seq) <= 1:
                return True
            if n == 0:
                return False
            if len(seq) + n * sum(seq) > 1 << n:
                return False
            for cut in range(len(seq) + 1):
                if all(
                    true(
                        tuple(
                            x if a == (j < cut) else 0
                            for j, x in enumerate(seq)
                            if a == (j < cut) or x
                        ),
                        n - 1,
                    )
                    for a in (True, False)
                ):
                    return True
            return False

        for t, q, b, _, fixed in d["one_lie"][:8]:
            self.assertTrue(true((1,) * q, t))
            self.assertFalse(true((1,) * (q + 1), t))
            self.assertEqual((b, fixed), ((1 << t) // (1 + t), 1 + t // 3))
        self.assertEqual(d["one_lie"][-1][1], 268)
        centers = data("contact", 62)["centers"][-1][3]
        x, y = [r[1] for r in centers[:2]]
        self.assertTrue(y[1] - 10**16 // 32 < x[0] < x[1] < y[0] + 10**16 // 32)
        fees = data("receipts", 62)["fees"]
        for h, ok, intervals in d["offsets"]["selected"]:
            u = 2_000_000 * h

            def distinguishes(z, u=u):
                return sum((a - z) // u != (b - z) // u for a, b in fees[:5:2]) >= 2

            self.assertEqual(distinguishes(u // 2), ok)
            self.assertTrue(distinguishes(99 * 2_000_000))
            for l, r in intervals:
                self.assertTrue(distinguishes(r))
                self.assertTrue(distinguishes((l + r) // 2))
        self.assertIn(50, d["offsets"]["full"])

    def test_cut_and_dates(self):
        d = data("cut")
        self.assertEqual(sum(v for i, v in d["boards"]), 397)
        for _, _, cuts in d["disjoint"]:
            for _, m, rule, counts in cuts:
                self.assertEqual(sum(n for (v, w), n in counts if w == m) % m, 0)
                if rule == "lower":
                    self.assertGreater(max(w for (_, w), n in counts), m)
        z = data("last")
        for r in z["proof"]:
            self.assertEqual(min(map(min, r["limits"])), 130)
            s = [{tuple(v) for v in names} for o, t, x, names in r["suppliers"]]
            self.assertFalse(s[0] & s[1])
        for rows in z["advice"].values():
            for a, b, f, C, (P, j), U, _, F in rows:
                self.assertEqual((P, U, F), (F, F, F))
                if C > F:
                    self.assertEqual(j, 8)
                if a == 9:
                    self.assertEqual((C, F), (67, 65))

    def test_recognition(self):
        d = data("reuse")
        c = 2 * sum(d["leaves"])
        self.assertEqual(d["extra"][0], [c + 5886, 41])
        self.assertTrue(all(v > c + 3 * 5886 for v, i in d["first"][2:]))
        self.assertEqual([x[-1] for x in d["rivals"]], [c, c + 3807])
        self.assertNotIn(34, d["constant"])
        self.assertEqual(d["editable"][0][0] - d["fixed_price"][0], 1971)
        self.assertEqual(Q(3963 - 48, 5886), Q(d["threshold"]))

    def test_two_ends(self):
        result = data("join")
        counts = {tuple(k): n for k, n in result["cases"]}
        self.assertEqual(sum(counts.values()), 512)
        self.assertEqual(counts[1, 1, 0], 1)
        self.assertEqual(result["new"] + result["remaining"], 199313)
        self.assertEqual(result["lifts"], [])
        self.assertTrue(result["controls"])

    def test_gain_path(self):
        from composition.sixtythree import movement_twentyone as q

        d = data("twentyone")
        self.assertEqual(d["prefix"], 25488)
        self.assertEqual([x["size"] for x in d["tabs"]], [4587522, 25488 * 144])
        for j, cost in enumerate(d["stats"]):
            # Count subsequences by final ratio and number of actual changes.
            T = {(0, 0, 0): 1}
            for p in (*q.A, *q.LAST):
                v = q.p.C[p][j]
                N = Counter(T)
                for (u, n, s), k in T.items():
                    N[v, n + 1, s + int(bool(n) and u != v)] += k
                T = N
            S = [(n, s, k) for (v, n, s), k in T.items() if n >= 13 and s <= 10]
            self.assertEqual({(n, s) for n, s, k in S}, {(13, 10)})
            self.assertEqual(sum(k for n, s, k in S), cost[0])
        for branch in d["tabs"]:
            self.assertEqual(branch["open"], sum(z["left"] for z in branch["post"]))
            for z in branch["post"]:
                self.assertEqual(z["settled"], sum(n for v, n in z["first"]))
                self.assertEqual(z["size"], z["settled"] + sum(z["follow"]))
        late = data("late")
        self.assertEqual(late["raw"][0], [3, 5, 11, 8])
        x, y = late["answers"]
        self.assertTrue(x)
        self.assertFalse(set(x) & set(y))
        self.assertEqual(bool(y), bool(late["overlap"]))

    def test_outage(self):
        d = data("third")
        prices = d["lower"]["selected"]
        self.assertEqual(sum(w * t for i, w, t, v in prices), 164)
        self.assertEqual(
            max(
                sum(w for i, w, t, v in prices if int(v, 16) >> j & 1)
                for j in range(1669)
            ),
            12,
        )
        self.assertEqual(d["baseline"][0][1][:2], [1341, None])
        self.assertEqual(d["baseline"][1][1][0], 1418)
        original = data("global", 62)
        self.assertTrue(
            all(x[2] == [487, 1418, 1428, 1429] for x in original["exposed"])
        )
        self.assertEqual(len(d["voucher"]), 8)
        self.assertTrue(all(not y for j, y, calls in d["voucher"]))
        self.assertEqual(len(d["patch"]) + original["retained"], 650)
        self.assertEqual(sum(b for _, b, root in d["patch"]), 6)
        self.assertTrue(all(root is not None for _, _, root in d["patch"]))
        self.assertEqual(len(d["late"]["partitions"]), 126)
        self.assertEqual(
            sum(a[-1] for a in d["late"]["partitions"]), d["late"]["total"]["checksum"]
        )
        self.assertEqual(d["late"]["total"]["scans"], 132300)
