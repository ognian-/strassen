"""Cross-check strict covers, real parities and adaptive payments."""

import json
from fractions import Fraction as Q
from pathlib import Path
from unittest import TestCase

from composition.sixty import movement_collatz as c


class Dates(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = json.loads(
            Path("artifacts/campaign60/movement_collatz.json").read_text()
        )

    def test_strict(self):
        x = Q(101, 100)
        for l, h, w in self.a["strip"]["cover"]:
            self.assertTrue(Q(l) < x < Q(h))
            self.assertLessEqual(len(w), 15)
            self.assertEqual(w.count("1") - c.latest(w).count("1"), 6)
            x = Q(h)
        self.assertGreater(x, Q(179, 100))

    def test_physical(self):
        src = c.read("movement_entry", 58)["entrance"]
        w, _, T = src["progressions"][-1]
        k, p = T[0][1], T[0][3]
        wins = [
            u
            for u, x, t in c.pool(22, p)
            if c.weights(len(u))[(x * pow(3, k, 131072) + 68631) % (1 << len(u))] >= t
        ]
        self.assertEqual(wins, [x[0] for x in src["offers"]])
        for r in self.a["strip"]["starts"]:
            n = r["N"]
            x = r["reference"]
            v = 1 << n
            y = (pow(3, r["K"], v) * (x + 5) - 1) % v
            b = ""
            t = ""
            for j in range(n):
                b += str(x & 1)
                t += str(y & 1)
                x = (x * 3 + 1 if x & 1 else x) // 2
                y = (y * 3 + 1 if y & 1 else y) // 2
            self.assertEqual(b, w + r["initial"] + "".join(x[0] for x in r["steps"]))
            self.assertTrue(t.endswith("".join(x[1] for x in r["steps"])))

    def test_payments(self):
        self.assertEqual(self.a["calendar"]["known"], [5, 5, 6])
        self.assertEqual(c.sensors(), self.a["calendar"])
        self.assertEqual(
            [x[-1] for x in self.a["ray"]["counts"]], [0, 80, 194, 223, 228]
        )
        for _, _, base, page, calls, reads, margin, _ in self.a["router"]:
            self.assertEqual(5 * (page - base - calls) - reads, margin)
