"""Independent corner and cover checks, plus rational exclusion replay."""

from collections import Counter
from decimal import Decimal as Real
from decimal import localcontext
from fractions import Fraction as Q
from itertools import combinations, product
from unittest import TestCase

from composition.fiftyfour.common import old, past
from composition.fiftyfour.widthproof import validate


class MovingMetric(TestCase):
    def test_cover(self):
        for row, count in zip(past(54, "trianglepath"), (317, 307, 305), strict=True):
            panels = row["cover"]
            self.assertEqual(sum(r["leaves"] for r in panels), count)
            self.assertEqual(len(panels), 3 * len(row["crossings"]) + 1)
            u = Q(15)
            for i, h in enumerate(panels):
                a, b = Q(h["a"]), Q(h["b"])
                if i % 3 == 2:
                    self.assertEqual((a, b), (Q(panels[i - 1]["a"]), u))
                else:
                    self.assertEqual(a, u)
                    u = b
                self.assertGreater(b, a)
                self.assertGreater(min(h["gaps"].values()), 0)
                self.assertEqual(sum(Q(n, 1 << d) for d, n in h["depth"]), 1)
                self.assertEqual(sum(h["reasons"].values()), h["leaves"] - 1)
            self.assertEqual(u, 32)
            for i, t in enumerate(row["crossings"]):
                left, right = panels[3 * i + 1 : 3 * i + 3]
                self.assertEqual([left["kind"], right["kind"]], t["transition"])
                self.assertEqual([Q(left[key]) * 10**40 for key in ("a", "b")], t["n"])
                for key in ("n", "w"):
                    self.assertEqual(t[key][1] - t[key][0], 1)
                if t["event"] == "endpoint":
                    self.assertEqual(t["first_jump"], [-1, 1])
                    self.assertGreater(t["second_jump"][0], 4 * 10**20)
                elif t["event"] == "delta":
                    self.assertGreater(t["first_jump"][0], 0)
                    self.assertLess(t["vertex_change"][1], 0)
                else:
                    self.assertEqual(t["event"], "opposite")
                    self.assertLess(t["first_jump"][1], 0)

    def test_integer_brackets(self):
        rows = past(54, "widthguards")
        self.assertEqual(
            Counter(h["kind"] for h in rows), {"I": 35, "E": 1, "J": 3, "H": 15}
        )
        first = {(r["m"], r["n"]): r["w"] for r in old("tangencies")}
        for h, (m, n) in zip(rows, product((16, 18, 19), range(15, 33)), strict=True):
            self.assertEqual((h["m"], h["n"]), (m, n))
            if n in (15, 32):
                self.assertEqual(h["w"], first[m, n])
            self.assertEqual(h["w"][1] - h["w"][0], 1)
            self.assertGreater(h["signs"][0][0], 0)
            self.assertLess(h["signs"][1][1], 0)
            w = Q(h["w"][0], 10**30)
            x, t, c = map(Q, h["inner"])
            self.assertTrue(0 < x < t < c < 1)
            for i, j, k, l in product(range(2), repeat=4):
                v = n + j * w
                a, b = m + i * w + k * v, l * v
                for d, e, upper in ((x, t, True), (t, c, True), (x, c, False)):
                    A = (1 - d * e) ** 2 * (2 * a + 1) / (2 * (a + b + 2))
                    B = (d + e) ** 2 * (2 * b + 1) / (2 * (a + b + 2))
                    z = (1 + d * e) ** 2 - A - B
                    if upper:
                        self.assertTrue(z > 0 and z * z > 4 * A * B)
                    else:
                        self.assertTrue(z < 0 or z * z < 4 * A * B)

    def test_irrational(self):
        for row, (m, n, k, H, bounds, sep, mates) in zip(
            past(54, "widthguards"), past(54, "widthproof"), strict=True
        ):
            self.assertEqual((m, n, k), (row["m"], row["n"], row["kind"]))
            h = (4 * 19 + 2 * 44) * 64 if k == "I" else 2 * (19 + 28) * 256
            self.assertEqual(H[:2], [h, 64 if k == "I" else 256])
            self.assertGreater(H[-1], 0)
            self.assertEqual(validate(row, h, bounds), sep)
            if k != "I":
                self.assertTrue(mates[0][0] > 4800 * 10**24 > 40 * 10**24 > mates[1][1])


class WheelSupport(TestCase):
    def test_domain_and_scale(self):
        results = past(54, "wheelhull")
        for h, n in zip(results["global"], (136882, 313383), strict=True):
            self.assertEqual(sum(Q(z, 1 << d) for d, k, z in h["hist"]), 1)
            self.assertEqual(sum(z for d, k, z in h["hist"]), n)
            self.assertTrue(min(h["pivots"]) > 0)
            self.assertLess(h["peak"], h["request"][5])
        u = Q("0.5095")
        for h in results["tubes"]:
            self.assertEqual(Q(h["address"][0]), u)
            u = Q(h["address"][1])
            self.assertLess(h["contraction"], 10**12)
            self.assertLess(h["derivative"][1], 0)
            self.assertTrue(all(a > 0 for a, b in h["weights"]))
        self.assertEqual(u, Q("0.5105"))
        a, b, c = results["exact"]
        self.assertTrue(c["scale"][1] < b["scale"][0] < a["scale"][0])
        self.assertGreater(results["controls"]["scaled_support"][0], 212 * 10**22)

    def test_original_radii(self):
        # Independent check using physical, untransformed radii. Eliminate
        # both interior nodes in one 2 by 2 Schur complement.
        pairs = list(combinations(range(4), 2))

        def template(z):
            v = list(map(Real, ["1", "1.4", ".8", "1.3", z, ".73"]))
            C = [[Real(0)] * 6 for a in range(6)]
            for f in [(0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 3, 5), (3, 4, 5), (3, 0, 4)]:
                x, y, t = [v[i] for i in f]
                r = (x * y * t / (x + y + t)).sqrt()
                for i, j in combinations(f, 2):
                    C[i][j] += r / (v[i] + v[j])
                    C[j][i] = C[i][j]
            a, b, c = sum(C[4]), C[4][5], sum(C[5])
            return [
                C[i][j]
                + (
                    C[i][4] * (c * C[j][4] + b * C[j][5])
                    + C[i][5] * (b * C[j][4] + a * C[j][5])
                )
                / (a * c - b * b)
                for i, j in pairs
            ]

        def wheel(values, p):
            s = [Real(0)] * 4
            rim = [[Real(0)] * 4 for _ in s]
            r = [None if x == 1 else x / (1 - x) for x in values]
            for i in range(4):
                x, y = r[i - 1], r[i]
                a, b = p[i - 1], p[i]
                if x is None:
                    s[b] += y.sqrt() / (1 + y)
                elif y is None:
                    s[a] += x.sqrt() / (1 + x)
                else:
                    rho = (x * y / (1 + x + y)).sqrt()
                    s[a] += rho / (1 + x)
                    s[b] += rho / (1 + y)
                    rim[a][b] = rim[b][a] = rho / (x + y)
            return [rim[i][j] + s[i] * s[j] / sum(s) for i, j in pairs]

        def val(row):
            a, b = row
            return Real(a + b) / (2 * 10**46)

        with localcontext() as ctx:
            ctx.prec = 70
            for z, h in zip(
                ("0.5095", "0.51", "0.5105"),
                past(54, "wheelhull")["exact"],
                strict=True,
            ):
                a, b, c, d, e, j, k, _r, _s = map(val, h["unknowns"])
                weights = list(map(val, h["weights"]))
                shapes = [wheel((a, b, a, b), (0, 1, 2, 3))]
                for l, q in product((0, 2), (1, 3)):
                    shapes.append(wheel((1, c, d, e), (2 - l, l, q, 4 - q)))
                for t in shapes:
                    F = sum(t) + (k - 1) * t[1] + (j - 1) * t[4]
                    self.assertLess(abs(F - val(h["support"])), Real("1e-43"))
                for target, values in zip(
                    template(z), zip(*shapes, strict=True), strict=True
                ):
                    self.assertLess(
                        abs(
                            sum(x * y for x, y in zip(values, weights, strict=True))
                            - val(h["scale"]) * target
                        ),
                        Real("1e-43"),
                    )


class ContactChanges(TestCase):
    def test_slack(self):
        p = past(54, "slackpaths")
        self.assertEqual(len(p["old"]), 6)
        for i, k, w in p["old"]:
            self.assertEqual(len(k), 3)
            self.assertTrue(min(w) > 0 and 0 <= 10**20 - sum(w) < 3)
        E = past(54, "takeover")["P"]["rows"]
        self.assertEqual(sum(map(len, p["edges"])), 119)
        z = Counter()
        for row, parts in zip(E, p["edges"], strict=True):
            for i, (v, names, coeff, events) in enumerate(parts):
                self.assertEqual(v, row["events"][i][0])
                self.assertGreater(min(coeff), 0)
                for side, (a, b) in enumerate(events):
                    j = i + side
                    seg = bool(0 < j < len(parts) and row["events"][j][4][0][0])
                    self.assertEqual([q for q, w in enumerate(b) if not w], a)
                    self.assertEqual(len(a), int(seg))
                    z.update(str(names[q]) for q in a)
        self.assertEqual(z, {"-8": 13, "-18": 16, "x1": 16, "y0": 13})
        for row in p["moving"] + [q for u, v, h in p["crossings"] for q in (u, v)]:
            self.assertGreater(min(a for a, b in row["release"]), 0)
            self.assertLessEqual(sum(a for a, b in row["balance"]), 10**24)
            self.assertGreaterEqual(sum(b for a, b in row["balance"]), 10**24)
        self.assertEqual(
            Counter((a["kind"], b["kind"]) for a, b, j in p["crossings"]),
            {("I", "E"): 3, ("E", "J"): 1, ("E", "H"): 2, ("J", "H"): 1},
        )
