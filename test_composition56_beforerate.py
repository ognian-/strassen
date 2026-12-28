"""Direct service billing, depth and matrix tests for the joint grade panels."""

import unittest
from fractions import Fraction
from itertools import combinations

from composition.fiftyfive.gradebook import bind, book
from composition.fiftyfour._window import menu
from composition.fortyseven.common import past


def area(source, start):
    d, _s, roster, cols, prices, flags = source
    h = 9_000_000 if d == 4 else 200_000_000
    out = []
    for order in menu(roster):
        value = t = 0
        for row, x in order[start:] + order[:start]:
            j = cols.index(x)
            t += prices[row][j]
            if t >= h:
                break
            if int(flags[row], 16) >> j & 1:
                value += min(h - t, h // 4)
        out.append(value)
    gap = max(1, max(out) - min(out))
    return [Fraction(max(out) - v, gap) for v in out]


class Rate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.z = past(56, "beforerate")
        cls.q = cls.z["questions"]["joint"]
        cls.vec = [r[1] for r in cls.q["catalogue"]]

    def test_fixed(self):
        balanced = [q for q in self.vec if q.bit_count() == 8]
        self.assertEqual(len(balanced), 3)
        self.assertTrue(
            all((u & v).bit_count() != 4 for u, v in combinations(balanced, 2))
        )
        code = {tuple(self.vec[t] >> i & 1 for t in self.q["fixed"]) for i in range(16)}
        self.assertEqual(len(code), 16)
        self.assertEqual(len(self.q["fixed"]), 5)

    def test_time_and_stock(self):
        z = past(56, "ratebank")
        for i in range(16):
            p = z["tree"]
            seen = []
            while isinstance(p, list):
                k, l, r = p
                seen.append(k)
                p = l if self.vec[k] >> i & 1 else r
            self.assertEqual(i, p)
            self.assertEqual(len(set(seen)), 4)
            self.assertTrue(set(seen) <= set(z["menu"]))
        self.assertEqual(len(z["five"]), 32)
        for bank, blocked in z["five"]:
            self.assertTrue(blocked)
            for s in blocked:
                self.assertEqual(s.bit_count(), 4)
                self.assertTrue(all((self.vec[k] & s).bit_count() != 2 for k in bank))

    def test_dual(self):
        active = self.z["dual"]
        rows = {
            (mode, r[0], r[1]): r
            for mode, body in enumerate([book(), bind(past(55, "gradebook"))])
            for r in body
        }
        value = Fraction(*map(int, active[2]))
        p, q = (
            [Fraction(int(k), int(a[1])) for k in a[0]] for a in (active[3], active[5])
        )
        self.assertEqual(sum(p), 1)
        self.assertEqual(sum(q), 1)
        self.assertGreaterEqual(min(p + q), 0)
        costs = [area(rows[j, d, start], x) for j, d, start, x in active[4]]
        self.assertTrue(
            all(
                sum(a * b for a, b in zip(row, p, strict=True)) == value
                for row in costs
            )
        )
        self.assertEqual(
            min(
                sum(a * b for a, b in zip(column, q, strict=True))
                for column in zip(*costs, strict=True)
            ),
            value,
        )

    def test_delay(self):
        for rate, n, t in self.z["report"]:
            self.assertTrue(all(sum(z[2]) == 0 for z in t))
            self.assertEqual(t[1][0][0], 1)
        self.assertEqual([r[2]["premium"] for r in self.z["arrival"]], [4, 4])
