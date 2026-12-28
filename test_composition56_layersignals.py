"""Direct point sums and independent angular readings on the ten supplied layers."""

import unittest
from cmath import exp, pi
from itertools import combinations
from math import log, prod

from composition.fiftysix import layersignals as L
from composition.fortyseven.common import past


def wave(x):
    return exp(2j * pi * x)


def obs(m, n, a, r):
    return sum(log(abs(wave(a / m) - r * wave(b / n))) for b in L.points(n))


class TestSignals(unittest.TestCase):
    def test_spectra(self):
        z = L.representatives()
        self.assertEqual(sorted(map(len, z)), [1] * 30 + [3] * 5)
        for k in (1, 2, 7, 11, 15, 33, 35, 1155):
            for m in L.EDGE:
                v = sum(wave(k * a / m) for a in L.points(m))
                self.assertLess(abs(v - L.tone(m, k)), 1e-8)
        for m, n in combinations(L.EDGE, 2):
            self.assertAlmostEqual(sum(obs(m, n, a, 1) for a in L.points(m)), 0)
        self.assertEqual(L.front(z, False)[1][0], (1155,))
        self.assertEqual(L.front(z, True)[1][0], (33, 35))

    def test_polynomials(self):
        for m in L.EDGE:
            self.assertEqual(len(L.phi(m)) - 1, len(L.points(m)))
            for x in (2, 3):
                self.assertEqual(
                    sum(a * x**i for i, a in enumerate(L.phi(m))),
                    (x**m - 1) * (x - 1) // prod(x**p - 1 for p in L.EDGE[m]),
                )
        self.assertEqual(L.read(10, 6, 1), L.read(10, 14, 1))
        self.assertNotEqual(L.read(10, 6, 1, 16), L.read(10, 14, 1, 16))
        self.assertEqual(L.read(10, 22, 1), (1, 0, 0, 0))
        for D, name in ((1, "unit"), (16, "damped")):
            for m, _, groups, items in past(56, "layersignals")[name]:
                for group in groups:
                    self.assertLess(
                        max(
                            abs(obs(m, n, 1, 1 / D) - obs(m, group[0], 1, 1 / D))
                            for n in group
                        ),
                        1e-8,
                    )
                for n, _, _, aliases in items:
                    for part in aliases:
                        self.assertLess(
                            max(
                                abs(obs(m, n, a, 1 / D) - obs(m, n, part[0], 1 / D))
                                for a in part
                            ),
                            1e-8,
                        )

    def test_offset(self):
        v = L.profile(6, 10)
        self.assertEqual(set(v), {(a * 154, 1) for a in L.points(15)})

        def signal(x, r):
            return sum(c * log(abs(1 - r * wave(x + j / L.WIDTH))) for j, c in v)

        self.assertAlmostEqual(signal(0, 1), signal(0.5, 1))
        steps = [signal(j / 100, 1 / 16) for j in range(51)]
        self.assertEqual(steps, sorted(steps))
        self.assertEqual(L.margin(L.representatives())[0][-1], (11, 3))
