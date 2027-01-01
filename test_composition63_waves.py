"""Arithmetic of the carried angular and switched-frame readings."""

import json
import unittest
from fractions import Fraction as Q
from math import gcd, ulp
from pathlib import Path


def data(tag, n=63):
    p = (
        Path(__file__).resolve().parent
        / "artifacts"
        / f"campaign{n}"
        / f"waves_{tag}.json"
    )
    return json.loads(p.read_text())


class Waves(unittest.TestCase):
    def test_denominators(self):
        d = data("height")
        for r, lost in enumerate(d["nullity"], 1):
            # A primitive reduced direction is recorded by the exact real
            # and imaginary parts of the fourth power of z / conjugate(z).
            phases = set()
            for t in range(1 - r, r + 1):
                a, b = r * r - t * t, 2 * r * t
                for _ in range(2):
                    a, b = a * a - b * b, 2 * a * b
                g = gcd(a, b)
                phases.add((a // g, b // g))
            self.assertEqual(2 * r - len(phases), lost)
        for q, (m, row, c) in d["board"]["return"].items():
            n = int(q)
            self.assertEqual(4 * sum(gcd(i, n) == 1 for i in range(n)), m)
            if row:
                p = int(next(iter(row)))
                self.assertEqual(n, p * p)
                self.assertEqual(c, 0)
        a, b, c, g = map(Q, d["board"]["angle"])
        self.assertEqual(c - a * b, g)
        self.assertNotEqual(c, a * b)

    def test_actual_shift(self):
        d = data("height")
        for delta, row in enumerate([d["one"], d["two"]], 1):
            counts = [0, 0, 0]
            for r in range(15655, 15666):
                for i in range(8):
                    a = (2 * r - 1) ** 2 + 1 + i * r
                    for j in range(30):
                        L = range(a + (j - a) % 30, a + r, 30)
                        R = range(a + delta + (j - a - delta) % 30, a + r + delta, 30)
                        if L != R:
                            counts[0] += 1
                            counts[1] += len(L) // 2
                            counts[2] += len(L) % 2
            c = row["cells"]
            self.assertEqual(counts, [c["moved"], c["moved_pairs"], c["moved_mids"]])
            h, v, u = row["signed_rank"]
            self.assertEqual(2 * h - v, u)
            self.assertEqual(h - v, row["extra_linear"])

    def test_matched_arcs(self):
        d = data("exchange")
        self.assertEqual(len(d["receipts"]), 88)
        for j, c in enumerate(d["receipts"]):
            r = 15655 + j // 8
            start = (2 * r - 1) ** 2 + (j % 8) * r
            for rows in c:
                for x, y in rows:
                    self.assertTrue(start + 2 <= min(x, y) < max(x, y) <= start + r)
                    self.assertEqual((x - y) % 30, 0)
                    self.assertEqual(gcd(x, 30), 1)
        for j in range(3):
            self.assertLessEqual(d["separate"][0][j], d["common"][0][j] + 1e-18)
            self.assertGreaterEqual(d["separate"][1][j], d["common"][1][j] - 1e-18)
        for r, banks in d["masks"].items():
            for b in banks:
                self.assertEqual(max(b["height"]) * 30, int(r))
                self.assertTrue(all(int(r) % v == 0 for v in b["height"]))
                for side in b["sides"]:
                    sums = [
                        sum(col) for col in zip(*side["charge_by_height"], strict=True)
                    ]
                    # Nonnegative norms, up to 12 terms summed in scalar vs
                    # array order. Maximum observed difference is one ulp.
                    for v, z in zip(sums, side["separate"], strict=True):
                        self.assertLessEqual(abs(v - z), 2 * max(ulp(v), ulp(z)))
            self.assertTrue(all(s["together"][0] == 0 for s in banks[1]["sides"]))

    def test_carried_cut(self):
        d = data("cut")
        self.assertEqual((d["joins"], d["edges"], len(d["trap"])), (2673, 116, 31))
        masks = [row[0] for *_, m in d["labels"] for row in m]
        self.assertEqual({q for q in masks if q.bit_count() == 4}, {101})
        self.assertTrue(all(m & 4 and m & 64 for m in d["old"]))
        self.assertFalse(d["without_B"])
        self.assertEqual(len(d["fixed"]), 4)
        self.assertEqual(d["full"][0][:2], [3, 1])
        for j, codes in d["persistent"]["timeline"]:
            self.assertEqual(len({tuple(w[:3]) for w in codes}), 8)
            self.assertEqual(max(w[3] for w in codes), 3 + (j >= 3))
            self.assertEqual(codes[2][0], codes[6][0])
        self.assertLessEqual(d["persistent"]["after"][0], d["persistent"]["forever"][0])
