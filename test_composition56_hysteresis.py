"""Replay ordinary ticks, the peak and the paid level tests."""

import json
from fractions import Fraction as Q
from pathlib import Path
from unittest import TestCase

from composition.fiftyfour.levels import direct

R = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/hysteresis.json").read_text()
)


def physical(x, steps):
    n = s = 0
    letters = []
    while n + s < steps:
        b = x % 2
        letters.append(b)
        if b:
            x = 3 * x + 1
            s += 1
        n += 1
        x //= 2
    peak = num = den = 1
    for b in reversed(letters):
        num = 2 * num + b * den
        if b:
            den *= 3
            peak *= 3
        peak = max(num, peak)
    return (n, s, x), Q(peak, den), letters


class TestCalendar(TestCase):
    def test_ten(self):
        for row in R["ten"] + R["delay_ten"]:
            x, y = map(int, row["starts"])
            m, N = row["steps"]
            pair, p, w = physical(x, N)
            trial = physical(y, N)[0]
            self.assertEqual(pair, trial)
            self.assertEqual(pair[:2], (m, N - m))
            self.assertEqual(p, 10 + Q(row["gap"]))
            self.assertEqual(x - y, (1 << row["prefix"]) - 5)
            self.assertNotIn("00", "".join(map(str, w)))
            self.assertLessEqual((p - 10) * 2 ** row["bits"], 1)

    def test_seventy(self):
        for row in R["seventy"] + R["delay_seventy"]:
            m, x, y, i, d, g = row["meeting"]
            N = row["ordinary"]
            (n, s, j), p, w = physical(int(x), N)
            self.assertEqual((n, s, j), physical(int(y), N)[0])
            self.assertEqual((m, i, d), (n, 6, 3))
            self.assertEqual(n + s, N)
            self.assertEqual(p - 70, Q(g))
            self.assertEqual(w[-row["m"] :], list(map(int, row["word"])))
            if row["seed"] <= 128:
                self.assertEqual(direct(row["word"]), row["levels"])
            if "changed_level" in row:
                J = row["levels"][0]
                self.assertLess(J, row["seed"])
                self.assertIn(row["changed_level"][4], (1, 2))

    def test_old_rotations(self):
        self.assertEqual([x[0] for x in R["rotation"]], [2, 3])
        self.assertEqual([a[:2] for a in R["rotation"][1][2] if a[3]], [[5, 6]])
        self.assertTrue(all(not a[3] for a in R["rotation"][0][2]))

    def test_three_bits(self):
        for k in range(25, 33):
            for r in range(8):
                w = "101" if (r - 2 * 3**k) % 8 == 0 else "011"
                x = 1 if w == "101" else 6
                y = 3**k * x + r
                departure = []
                for _ in range(3):
                    departure.append(y % 2)
                    y = (3 * y + 1) // 2 if y % 2 else y // 2
                self.assertGreaterEqual(sum(departure), 1 + int(w == "101"))

    def test_neutral(self):
        for c, k, a, N, x, y in R["neutral"]:
            x, y = int(x), int(y)
            self.assertEqual(y - 3**k * x, int(a))
            u = v = 0
            for i in range(N):
                if i < 6 * c:
                    self.assertEqual((x % 2, y % 2), (int(i % 6 != 0), int(i % 6 == 0)))
                u += x % 2
                v += y % 2
                x = (3 * x + 1) // 2 if x % 2 else x // 2
                y = (3 * y + 1) // 2 if y % 2 else y // 2
            self.assertEqual((x, u - v), (y, k))

    def test_four_vs_six(self):
        # Rigorous upper destinations after a forced zero and four or five ones.
        v = Q(1516, 1000)
        err = Q(1, 3**24)

        def advance(x, n):
            x = (x - 1 + err) / 2
            for _ in range(n):
                x = 3 * (x + err) / 2
            return x

        self.assertLess(advance(v, 3), Q(101, 100))
        self.assertLess(advance(v, 4), Q(131, 100))
        self.assertLess(advance(Q(131, 100), 5), Q(131, 100))
        self.assertLess(advance(Q(131, 100), 4), Q(101, 100))
