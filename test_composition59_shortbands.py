"""Checks on exact model bands including an independently perturbed tail."""

import json
from math import log
from unittest import TestCase

from composition.campaign59 import ARCHIVE
from composition.fiftynine.shortbands import ALPHA, LIMITS, recover


def power(x, y, u):
    return log(y / x) if not u else (y**u - x**u) / u


def base(b, y, q):
    # F = .5 s^alpha + .5 1{s>=2q}. Directly average min(1,(y/S)^b).
    return 0.5 * (y**ALPHA + y**b * (ALPHA * power(y, 1, ALPHA - b) + (2 * q) ** -b))


class TestBands(TestCase):
    def test_tail_and_amplitude(self):
        q = 1 / 16
        for b in [2, 2.5, 3, 4, 5, 6]:
            # Move the missing mass to q. Put a second compensating atom
            # at q from 2q when this is needed in the lower-bound pair.
            delta = ALPHA + 1 - b
            t = b * q ** (ALPHA + 1) / (2 * delta * (1 - 2**-b)) if b <= 3 else 0
            self.assertTrue(0 <= t < 0.5)
            for h in [1 / 512, 1 / 2048]:
                altered, raw = [], []
                for y in (h, 2 * h, 4 * h):
                    u = base(b, y, q)
                    corr = (q ** (ALPHA + 1) / 2 + t) * (y / q) ** b - t * (
                        y / (2 * q)
                    ) ** b
                    corr -= (
                        y ** (ALPHA + 1) + (ALPHA + 1) * y**b * power(y, q, delta)
                    ) / 2
                    if b <= 3:
                        self.assertAlmostEqual(
                            corr, 0.5 * b * y ** (ALPHA + 1) / delta, places=17
                        )
                    altered.append(u + corr)
                    raw.append(u)
                self.assertAlmostEqual(recover(h, b, raw), 0, places=8)
                self.assertAlmostEqual(recover(h, b, altered), 1, places=8)
                self.assertAlmostEqual(
                    recover(h, b, [x * 0.37 for x in altered]), 1, places=8
                )

    def test_readings(self):
        data = json.loads((ARCHIVE / "shortbands.json").read_text())
        self.assertEqual(len(data["bands"]), 27)
        for name, c in data["moments"].items():
            self.assertLess(abs(LIMITS[name] - c), 0.1)
        for m, name, k, p, c, d, choice in data["bands"]:
            self.assertEqual((name == choice), k != 8 or name == "weight")
            self.assertLess(abs(c - d), 6.1e-6)
            self.assertAlmostEqual(c, recover(2**-k, m / 2, p))

    def test_repeated(self):
        data = json.loads((ARCHIVE / "shortbands.json").read_text())
        both = json.loads((ARCHIVE / "doubleball.json").read_text())
        for row, trial in zip(data["bands"], both, strict=True):
            m, name, k, p, c, _, _ = row
            self.assertEqual(
                [m, name, k, c],
                [trial[t] for t in ("dimension", "law", "k", "same_point")],
            )
            for i, v in enumerate(trial["paired"]):
                self.assertLess(p[i] ** 2, v)
                self.assertLess(v, p[i])
                self.assertAlmostEqual(1 - 2 * p[i] + v, trial["miss"][i])
            if k >= 12:
                self.assertEqual(trial["decision"], name)
