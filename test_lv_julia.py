"""Recompute the jet coefficients and check the separation theorem off the loop panel."""

import json
from fractions import Fraction
from itertools import pairwise, product
from pathlib import Path
from unittest import TestCase

import mpmath as mp

from composition.lv_pilot.julia import compose

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign55_pilot/julia.json").read_text()
)


def winding(centres, x):
    # Both samples cross the line at height one only between y=0 and y=2.
    return sum(
        (b - d) // -2
        for (a, b), (c, d) in pairwise(centres + [centres[0]])
        if b != d and a + c > x
    )


def power(w):
    return tuple(
        sum(u.conjugate() * v for u, v in zip(w, w[j:])) for j in range(len(w))
    )


class Julia(TestCase):
    def test_return(self):
        for row in DATA["switch"]:
            z = row["centres"]
            w = winding(z, 3) - winding(z, 5)
            self.assertEqual(Fraction(row["multiplier"]), Fraction(2) ** w)
            self.assertEqual(
                compose((Fraction(x), 0) for x in row["weights"]), (Fraction(2) ** w, 0)
            )
            self.assertEqual(len([v for v in row["weights"] if v != "1"]), 1)
        self.assertEqual(*(r["open_lags"] for r in DATA["switch"]))

    def test_second_coefficient(self):
        for row in DATA["ordered"]:
            digits = {"1": 1, "3": -1, "6": 0}
            x = sum(digits[b] << j for j, b in enumerate(row["word"]))
            self.assertEqual(row["normalized"], x)
            self.assertEqual(row["return"], [512, 512 * x])
        self.assertEqual([x["normalized"] for x in DATA["ordered"]], [-301, -371])

    def test_unbalanced_also(self):
        for n in range(1, 8):
            seen = set()
            for v in product((1 + 0j, 1j, -1 - 1j), repeat=n):
                digits = [int(z.real - z.imag) for z in v]
                curv = sum(x << j for j, x in enumerate(digits))
                self.assertEqual(
                    compose((2, 2 * y) for y in digits), (2**n, (2**n) * curv)
                )
                seen.add((power(v), curv))
            self.assertEqual(len(seen), 3**n)

    def test_phase_collision(self):
        x, y, values = DATA["census"][2]["phase_collision"]
        self.assertNotIn(y, [x[i:] + x[:i] for i in range(len(x))])
        for w in (x, y):
            scores = [
                sum({1: 1, 3: -1, 6: 0}[t] << k for k, t in enumerate(w[i:] + w[:i]))
                for i in range(len(w))
            ]
            self.assertEqual(sorted(scores), values)

    def test_analytic_formula(self):
        with mp.workdps(55):
            h = mp.mpf(".5")

            def base(z):
                return z + h / 2 - (z / 2 + h / 2) * mp.cos(mp.pi * z)

            def change(z, s, a, d):
                u = z - h
                k = 1 + mp.pi**2 / 2
                P = (
                    -h / 2
                    + (a - 1 - mp.pi / 2) * u
                    + (a * d - mp.pi / 2 - s * k / 4) * u * u
                )
                return mp.sin(mp.pi * z) ** s * mp.exp(-s * u * u) * P

            for s in (2, 4, 8):
                for a, d in ((h, 0), (2, -1), (2, 0), (2, 1)):

                    def H(z, s=s, a=a, d=d):
                        return base(z) + change(z, s, a, d)

                    for n in (-1, 0, 1, 2):
                        for j in range(s):
                            self.assertLess(
                                abs(mp.diff(H, n, j) - mp.diff(base, n, j)),
                                mp.mpf("1e-38"),
                            )
                    for j, y in enumerate((h, a, 2 * a * d)):
                        self.assertLess(abs(mp.diff(H, h, j) - y), mp.mpf("1e-38"))

    def test_padded_marker(self):
        def read(w, q):
            peak = q
            for b in reversed(w):
                q = (2 * q + int(b)) / 3 ** int(b)
                peak = max(q, peak)
            return q, peak

        marker = "000000111110"
        self.assertEqual(read(marker, Fraction(1))[0], Fraction(17600, 243))
        for p in (1, 5, 9, 12):
            b = "1" * 18 + marker + "1" * (18 + (-48) % p)
            self.assertEqual(len(b) % p, 0)
            q, peak = read(b, Fraction(94))
            self.assertLess(q * 70, 94)
            self.assertLessEqual(peak, 94)
