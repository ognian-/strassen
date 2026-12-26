"""Independent corner and cover checks, plus rational exclusion replay."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product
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
