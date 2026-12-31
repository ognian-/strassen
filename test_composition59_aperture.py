"""Independent quadrature, schedules and the first damaged margin."""

import json
import unittest
from itertools import pairwise, product
from math import cos, gcd, pi

import numpy as np
from numpy.polynomial.legendre import leggauss

from composition.campaign59 import ARCHIVE


def values(m):
    r, weights = leggauss(80)
    r = (r + 1) / 2
    taps = []
    for i in range(m + 1):
        c = cos(pi * i / m)
        f = (1 - r) ** 2 * (1 - r * c) / (1 - 2 * c * r + r * r)
        taps.append([1 / 3 + c / 12, float(f @ weights) / 2, 2 - 2 * c])
    return np.array(taps)


def histories(m):
    U = [j for j in range(1, 2 * m) if gcd(j, 2 * m) == 1]

    def rows(steps, starts):
        return np.array(
            [
                [
                    min(a, 2 * m - a)
                    for j in range(2 * m)
                    for a in [(x + d * j) % (2 * m)]
                ]
                for x, d in product(starts, steps)
            ]
        )

    return U, rows([2 * (g % m) for g in U], range(0, 2 * m, 2)), rows(U, range(2 * m))


class TestAperture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boards = json.loads((ARCHIVE / "aperture.json").read_text())

    def test_tables(self):
        for board in self.boards:
            m = board["m"]
            I = values(m)
            for i, labels in enumerate(board["labels"]):
                for kind, a, b, q in labels:
                    k = 2 if kind == "chord" else i
                    self.assertAlmostEqual(
                        q / 1e14, abs(I[a, k] - I[b, k]) / 2, delta=4e-14
                    )
            for d, j, k, count in board["phases"][0]["pairs"]:
                if not d:
                    self.assertEqual((j, k, count), (0, 0, m * (m + 1)))
                    continue
                a = m - (d - 1) // 2
                for i, r in enumerate([j, k]):
                    self.assertAlmostEqual(
                        (I[a - 1, i] - I[a, i]) / 2,
                        board["labels"][i][r][-1] / 1e14,
                        places=13,
                    )
                self.assertEqual(
                    count, m * sum(gcd(z, m // d) == 1 for z in range(m // d))
                )

    def test_worst_physical_histories(self):
        for board in self.boards:
            m = board["m"]
            I = values(m)
            for phase in board["phases"]:
                for chord, changes, count, joint, opts in phase["damaged"]:
                    self.assertGreaterEqual(count, joint)
                    for i, (r, hits, travel, word, (s, g, t, h), ranks) in enumerate(
                        opts
                    ):
                        self.assertGreaterEqual(hits, joint)
                        self.assertLessEqual(
                            sum(a != b for a, b in pairwise(word)), changes
                        )
                        self.assertTrue(all(gcd(a, 2 * m) == 1 for a in word))
                        self.assertEqual(
                            (s % 2, gcd(g, 2 * m), gcd(h, 2 * m)), (0, 2, 1)
                        )
                        if phase["phase"] != "independent":
                            self.assertEqual(s, t)
                        if phase["phase"] == "fixed":
                            self.assertEqual(s, 0)

                        def at(u, k, s=s, g=g, m=m, t=t, h=h, I=I):
                            x = (s + u * g) % (2 * m)
                            y = (t + u * h) % (2 * m)
                            return (
                                abs(I[min(x, 2 * m - x), k] - I[min(y, 2 * m - y), k])
                                / 2
                            )

                        fees = [at(j * a, i) for j, a in enumerate(word, 1)] + [
                            at(0, 2)
                        ] * chord
                        for q, v in zip(ranks, fees, strict=True):
                            self.assertAlmostEqual(
                                v, board["labels"][i][q][-1] / 1e14, places=13
                            )
                        self.assertEqual(r, sorted(ranks)[-2])
            self.assertEqual(board["phases"][0]["damaged"][3][3], 0 if m == 15 else 4)

    def test_outside_board(self):
        # Direct evaluation, no quotient by simultaneous stride multiplication
        # of histories or reflection. Use a second prime and a square.
        for m in (3, 5, 7, 9, 11, 25):
            U, X, Y = histories(m)
            F = values(m)[:, 1]

            def score(v, F=F, X=X, Y=Y):
                Z = abs(F[X[:, None, v]] - F[Y[None, :, v]])
                return np.sort(Z, axis=2)[:, :, -2].min() / 2

            def level(d, m=m, F=F):
                j = m - (d - 1) // 2
                return (F[j - 1] - F[j]) / 2

            self.assertAlmostEqual(
                score([1, 2, 3, 4]), level(1 if m % 3 else 3), places=13
            )
            if m == 25:
                self.assertAlmostEqual(score([13, 2, 3, 4]), level(3), places=13)
            if m in (7, 11):
                for k, b in product([1, 2, 3], U):
                    self.assertAlmostEqual(
                        score(
                            [j * (1 if j <= k else b) % (2 * m) for j in range(1, 5)]
                        ),
                        level(1),
                        places=13,
                    )
