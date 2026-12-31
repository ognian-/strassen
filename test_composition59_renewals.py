"""Independent finite checks on physical renewal certificates."""

import functools
import operator
from math import comb
from unittest import TestCase

from composition.fiftyseven.movement import read


class TestRenewals(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.R = read("renewals", 59)

    def test_deadlines(self):
        for base, e, menu in self.R["packing"]:
            found = {True: [], False: []}
            for a, b, raw, _, _, cases in menu:
                n = a + b
                for drift, split, candidate, *_ in cases:
                    if candidate is None:
                        continue
                    self.assertEqual(drift, e)
                    D, k, l, pay, t = candidate
                    self.assertEqual(t, (n + D - 1) // D)

                    def total(d, n=n, a=a, b=b, k=k, l=l, e=e, split=split):
                        value = n.bit_length() + 3 + k + 1 + (l + 1 if split else 0)
                        for x, r in ((a, k), (b, l)):
                            p = x / n
                            q = (1 - p) * 2.0**-e
                            lam = p * q
                            value += (r + 1) * (p + (d - 1) * lam)
                            # Each quotient pulse charges every surviving older run.
                            value += sum(
                                (p + (d - 1 - i) * lam) * (1 - q) ** i
                                for i in range(1 << r, d, 1 << r)
                            )
                        return value

                    check = n // D * total(D) + (total(n % D) if n % D else 0)
                    self.assertLess(check, base - raw)
                    self.assertLess(abs(pay - check), 1.00001)
                    found[split].append(D)
            self.assertTrue(all(found.values()))

    def test_hidden(self):
        for k, r in self.R["watch"]["frontiers"].items():
            low = r["hidden"][1]
            self.assertEqual(len(low), 13 if k[1] == "1" else 5)
            self.assertEqual(low[0], 29 if k[0] == "0" else 11)
            for x, y, z in zip(r["revealed"][1], low, r["renewed"][1], strict=True):
                self.assertLessEqual(x, y)
                self.assertLessEqual(y, z)
        self.assertEqual(len(self.R["watch"]["hard"]), 8)

    def test_signals(self):
        for i, p in enumerate(self.R["signals"]):
            self.assertEqual(p["plain"][0], 3 + i)
            self.assertEqual(len(p["plain"][1]), 3 + i)
            self.assertEqual(
                sorted(functools.reduce(operator.iadd, p["plain"][2], [])),
                list(range(128)),
            )
            self.assertEqual(p["start"], 57344 + i * 16384)
            for a, b, c, _ in p["clock"].values():
                self.assertLessEqual(len(a[1]), b[0])
                self.assertLessEqual(len(c[1]), b[0])

    def test_paid_addresses(self):
        from itertools import combinations

        p = self.R["signals"][1]
        self.assertEqual(p["additional_bit"], [])
        self.assertEqual(p["short"][0], 3)
        A, B, C, D = map(set, p["plain"][2])
        self.assertEqual([A, B, C | D], list(map(set, p["short"][2])))
        self.assertEqual([len(x) for x in (A, B, C, D)], [41, 3, 34, 50])
        # Reconstruct the physical offers directly on the three varying axes.
        row = read("forced", 55)["proof"]
        U = [1, 1, 1, 1, 3, 3, 3, 1, 0, 0]

        def image(i):
            x = [int(b) for b in format(row["records"][i], "010b")]
            o = [1, *x, *[a * b for a, b in combinations(x, 2)]]

            def lift(j):
                u = list(U)
                y = list(x)
                c = -3
                if j >= 0:
                    u[j] = (-u[j]) % 7
                    y[j] ^= 1
                    c = (U[j] - 3) % 7
                q = c + sum(a * b for a, b in zip(u, y, strict=True))
                self.assertEqual(q % 7, 0)
                return q // 7

            return [
                *[o[k] for k in row["basis"]],
                lift(-1),
                *[o[k] if k >= 0 else lift(-1 - k) for k in row["supplement"]],
            ]

        columns = [image(i) for i in [0, 15, 14]]
        for i, (z, x, y) in enumerate(zip(*columns, strict=True)):
            self.assertEqual(
                (x - z, y - z),
                (1, 0) if i in (7, 52) else (0, 1) if i in (8, 53) else (0, 0),
            )
        for off in (7, 52, 8, 53):
            obs = {
                tuple(
                    (a * (x - z) + b * (y - z))
                    for i, (z, x, y) in enumerate(zip(*columns, strict=True))
                    if i != off
                )
                for a, b in ((0, 0), (0, 1), (1, 0), (1, 1))
            }
            self.assertEqual(len(obs), 4)

    def test_calendar(self):
        for p in self.R["reserve"][1]:
            q = p["q"]
            self.assertEqual(p["debt"], q - (p["B"] + 1) // 2)
            self.assertEqual(len(p["blocked"]), p["moves"])
            self.assertLessEqual(max(p["blocked"]), p["B"])
        seq = [self.R["horizons"]["meet"][str(t)][2][0] for t in range(16)]
        self.assertEqual(seq, sorted(seq))
        self.assertEqual((seq[3], seq[6]), (6, 7))
        self.assertEqual([x[0] for x in self.R["assignment"]["1234/0/0"]], [3, 3, 4, 4])
        for _, _, _, _, rows in self.R["routed"]:
            self.assertEqual(rows[-1][3], 0)
            self.assertGreater(rows[-1][-1], 0)

    def test_lifts(self):
        for w, r, offers, C in self.R["entrance"]:
            fixed = 17 - len(w)
            counts = {s: c for s, h, c in offers}
            for s, h, c in offers:
                free = len(s) - fixed
                self.assertEqual(sum(c), 2**free)
                self.assertEqual(max(c), comb(free, free // 2))
            for s, t, d, L, W in C:
                self.assertGreaterEqual(counts[s][t], 1)
                self.assertEqual(t + d, s.count("1"))
                self.assertEqual(W[-len(s) :].count("1"), t)
                self.assertGreater(L, 80)

    def test_harmonics(self):
        s = self.R["spectra"]
        self.assertEqual(s["degrees"][-1], [6, 64])
        self.assertEqual(sum(v for _, v in s["spectra"]), 336)
        self.assertEqual(min(z for _, z in s["cheapest"]), 60)
        self.assertEqual(min(s["cut"][4:]), 15)
        self.assertEqual([u["price"] for u in self.R["addresses"]], [36, 74])

    def test_irregular_deadline(self):
        from fractions import Fraction as Q
        from itertools import product

        def bound(z, r, up):
            # Monotone repeated multiplication, denominators fixed and
            # rounded outwards at each step.
            scale = 1 << 112
            t = scale
            for b in bin(r)[2:]:
                t = (t * t + up * (scale - 1)) // scale
                if b == "1":
                    t = (t * z.numerator + up * (z.denominator - 1)) // z.denominator
            return Q(t, scale)

        for base, e, menu in self.R["packing"]:
            for split in (0, 1):
                D = (
                    min(c[2][0] for *_, T in menu for c in T if c[1] == split and c[2])
                    - 1
                )
                for a, b, raw, *_ in menu:
                    n = a + b
                    m = (n + D - 1) // D
                    vals = []
                    for x in (a, b):
                        p = Q(x, n)
                        q = (1 - p) / 2**e
                        costs = []
                        for k in range(n.bit_length() + 1):
                            d = 1 << k
                            y = bound(1 - q, d, 0)
                            z = bound(1 - q, d, 1)
                            h = k + 1 + y / (1 - y)
                            R = p * q * h
                            A = max(
                                Q(0), p * (1 - q) * h - p * q * d * z / (1 - z) ** 2
                            )
                            tail = p * (m - Q(n, D) * (1 - bound(1 - q, D, 1)))
                            costs.append(n * R + m * A - tail)
                        vals.append(costs)
                    best = min(
                        vals[0][i]
                        + vals[1][j]
                        + m * (n.bit_length() + 3 + i + 1 + split * (j + 1))
                        for i, j in product(range(len(vals[0])), repeat=2)
                        if split or i == j
                    )
                    self.assertGreaterEqual(raw + best, base)
