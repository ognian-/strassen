"""Independent checks for the two clocks and simultaneous interpolation."""

import json
from math import pi
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive.pairedstrips import neighborhoods, proofpi


def data():
    archive = Path(__file__).parent / "artifacts"
    return json.loads((archive / "campaign55/pairedstrips.json").read_text())


class Catalogue(TestCase):
    def test_return(self):
        proofpi()
        for record, marks in zip(
            data()["rotations"], ((1, -1), (1, 1, -1)), strict=True
        ):
            for row, dx in zip(
                record["placements"], ((1, 0, 2, 1, -4), (1, 2, 0, 1, -4)), strict=True
            ):
                wave = [
                    dx[t % 5] * marks[t % len(marks)] for t in range(5 * len(marks))
                ]
                self.assertEqual(row["powers"], wave)
                signed = []
                for lo, hi in row["millis"]:
                    # Compose a*u + c*u^3 in chronological order by Horner.
                    A, B = 1, 0
                    for exponent in wave:
                        a = 2.0**exponent
                        c = -(pi**3) / 12 - 8 * (1 + pi**2 / 2) * (a - 1 - pi / 2)
                        A, B = a * A, a * B + c * A**3
                    self.assertEqual(A, 1)
                    self.assertLess(0, lo)
                    self.assertLess(lo, B * 1000)
                    self.assertLess(B * 1000, hi)
                    wave = wave[1:] + wave[:1]
                    signed.append(B)
                lo, hi = row["mean_millis"]
                self.assertLess(lo, sum(signed) * 1000 / len(signed))
                self.assertLess(sum(signed) * 1000 / len(signed), hi)
            X, Y = record["placements"]
            for a, b in X["millis"]:
                for c, d in Y["millis"]:
                    self.assertTrue(b < c or d < a)

    def test_labels(self):
        lab = data()["labels"]
        words = lab["wind"] + [
            p["powers"] for r in data()["rotations"] for p in r["placements"]
        ]
        for k, size, ambiguous in lab["contexts"]:
            pairs = {
                (tuple((w * 45)[j : j + k]), w[j - 1])
                for w in words
                for j in range(len(w))
            }
            prefixes = [v for v, _ in pairs]
            self.assertEqual(size, len(set(prefixes)))
            self.assertEqual(
                ambiguous, len({v for v in prefixes if prefixes.count(v) > 1})
            )
        self.assertEqual(60, size)

    def test_disk(self):
        self.assertEqual(neighborhoods(), data()["disk"])
        self.assertEqual(sum(data()["disk"]["old"].values()), 32256)
        for value, slope in ((4 + 3j, 2 - 5j), (-3 + 4j, -1j)):
            A, B = value.real, value.imag
            C, D = slope.real, slope.imag
            p = [A + D / 2, B + (B - C) / 2, D / 2, (B - C) / 2]
            for z in (1j, -1j):
                self.assertEqual(sum(t * z**i for i, t in enumerate(p)), A + B * z)
                self.assertEqual(
                    sum(t * i * z ** (i - 1) for i, t in enumerate(p)), C + D * z
                )
