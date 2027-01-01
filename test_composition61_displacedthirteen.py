import unittest
from fractions import Fraction as Q
from itertools import combinations

import numpy as np

from composition.sixtyone import displacedthirteen as d
from composition.sixtyone.calibrations import old


class Tiny(unittest.TestCase):
    def test_constants(self):
        r = Q("0.00005")
        self.assertLess(
            Q("5.47") * (Q("1.872e-6") * (Q("4.83") + 38 * r) + Q("2.5") * r * r), r
        )
        self.assertLess(Q("13.93") * Q("7.006") * r, Q(1, 204))
        self.assertLess(1 + 15 * r / (1 - 5 * r), Q("1.001"))
        self.assertLess(
            1 + 30 * r / (1 - 5 * r) + 75 * r * r / (1 - 5 * r) ** 2, Q("1.002")
        )
        self.assertLess(Q("5.47") * (Q("1.872e-6") * 38 + 5 * r), 1)
        for m in (3, 5, 6):
            c = np.cos(np.pi / m)
            h = 1 - c
            s = np.sin(np.pi / m)
            t = np.array(
                [[1, 1, -1, -1], [0, h - 1j * s, 0, 0], [0, 0, h + 1j * s, 0]]
            ).T
            G = np.linalg.qr(np.concatenate([t.real, t.imag]))[0]
            N = G[:4] + 1j * G[4:]
            for p in ([1, -1, 1], [0, 0, 1], [0, 1, 0], [1, 0, 0]):
                v = t @ p
                v /= np.linalg.norm(v)
                z = v[[3, 2, 1, 0]] * [1, -1, -1, 1] @ N
                singular = np.linalg.svd([z.real, z.imag], compute_uv=False)
                target = (
                    [(2 - h) / 4, h / (4 - h)] if p[0] else [1, (2 - h) / (2 * (4 - h))]
                )
                np.testing.assert_allclose(singular**2, target)
                self.assertLess(np.hypot(1, 1 / singular[1]), 5.47)

    def test_high_fee(self):
        for m, r, u in old(61, "displacedthirteen"):
            A = np.asarray(d.products(m), dtype=float) / float(d.GRID)
            T = d.b.fixed(m, d.target(m)) / d.b.UNIT
            M = np.asarray(
                [np.delete(A, k, axis=0) for k in combinations(range(13), 2)]
            )
            C = T @ np.linalg.pinv(M)
            self.assertLess(np.linalg.norm(C, 1, axis=2).max(), r["gain_upper"])
            self.assertLess(
                np.linalg.norm(C @ M - T, axis=2).max(), r["error_millionths"] * 1e-6
            )
            k, j, v, lbound = r["dual"]
            v = np.asarray(v, dtype=float)
            self.assertGreater(
                (T[j] @ v - 0.001 * np.linalg.norm(v))
                / np.abs(np.delete(A, k, axis=0) @ v).max(),
                lbound / 1000 - 1e-6,
            )
            self.assertGreater(lbound, 2_000_000)
            self.assertLess(u["gain_milli"], 100000)
            self.assertLess(r["error_millionths"] * 1e-6 + 8 / 65536, 0.001)
