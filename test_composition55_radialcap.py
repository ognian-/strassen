"""Cross-check the radial polynomial obstruction using independent projections."""

import json
from fractions import Fraction as Q
from math import comb
from pathlib import Path
from unittest import TestCase

import numpy as np

from composition.fiftyfive.radialcap import cums


class Radial(TestCase):
    def test_isotropic(self):
        # Independent standardized uniform columns, no binary inputs.
        # Compare with direct coefficient convolution on their squared radii.
        from composition.fiftyfive.radialcap import moments

        y = [Q(1)] + [Q(0)] * 5
        for _ in range(6):
            y = [
                sum(comb(j, k) * y[j - k] * Q(3**k, 2 * k + 1) for k in range(j + 1))
                for j in range(6)
            ]
        I = [[int(i == j) for j in range(6)] for i in range(6)]
        b = moments(I, [])
        self.assertEqual(y[:4], b[:4])
        self.assertLessEqual(b[4], y[4])
        self.assertLessEqual(y[5], b[5])
        self.assertEqual(cums(False), [0, 1, -2, 16, -272, 7936])

    def test_direct(self):
        d = json.loads(
            (Path(__file__).parent / "artifacts/campaign55/radialcap.json").read_text()
        )
        M = d["width"]
        A = np.array(
            [
                [1 - i % 2, i % 2, *[comb(i, k) for k in d["orders"]]]
                for i in range(1, M)
            ],
            dtype=float,
        )
        q, r = np.linalg.qr(np.vstack([np.sqrt(3) * A, np.eye(6)]))
        u = (q * q).sum(axis=1)
        h = u[:-6]
        v = u[-6:]
        m2 = 48 - 2 * sum(h * h) - 1.2 * sum(v * v)
        m3 = 480 + 30 * (m2 - 48) + 16 * sum(h**3) + 48 / 7 * sum(v**3)
        self.assertAlmostEqual(m2, d["moments"][2] / 10**8, 7)
        self.assertAlmostEqual(m3, d["moments"][3] / 10**8, 7)
        D = np.log(abs(np.diag(r))).sum()
        # Integrate the positive part over the six-ball without symbolic expansion.
        co = np.array([-1, 5]) * 1.0
        co = np.convolve(np.convolve(co, [1, -30, 200]), [1, -30, 200])[::-1]
        integral = sum(3 * t * 5.0 ** (i + 3) / (i + 3) for i, t in enumerate(co))
        bill = np.dot(co, d["moments"]) / 10**8
        ratio = (
            (22 / 7) ** 3
            / 6
            * integral
            / bill
            * np.exp(D - (M - 1) * np.log(2) - 3 * np.log(12))
        )
        self.assertAlmostEqual(ratio**2, d["leading"] / 10**6, 5)
