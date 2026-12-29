"""Independent orbit moments and wave-score tests."""

from itertools import permutations
from unittest import TestCase

import numpy as np

from composition.fiftyfive import ulamfields as lv
from composition.fiftyseven.waveinside import experiment, permute, phase, scalar


class Fields(TestCase):
    def test_covariance(self):
        # One nonconstant group with four elements. All 24 permutations.
        r = 120
        n = 100 + np.arange(8 * r)
        m = permute(n, r, 2)
        y = np.zeros(8 * r)
        z = np.zeros((1, len(y)))
        I = np.arange(0, r, 30)
        y[I] = [3, 5, 8, 2]
        z[0, I] = [-3, 5, 1, 7]
        vals = scalar(y, z, m, [("all", None)])["all"][:, 0]
        all_values = [(np.array(p) - y[I].mean()) @ z[0, I] for p in permutations(y[I])]
        self.assertAlmostEqual(vals[8], np.var(all_values))
        self.assertAlmostEqual(vals[5], all_values[0])
        self.assertAlmostEqual(np.mean(all_values), 0)
        self.assertAlmostEqual(vals[7], (y[m[-1]][I] - y[I].mean()) @ z[0, I])
        for offset in (3, 17):
            new = scalar(y + offset, z - offset, m, [("all", None)])["all"]
            np.testing.assert_allclose(new[:, 0], vals, atol=2e-10)

    def test_phases(self):
        t = np.array([[14.0, 25.0, 32.0], [33.0, 44.0, 60.0]])
        P, Q = phase(400, 200, t)
        x = 400 + np.arange(202) + 0.5
        for i, G in enumerate(t):
            w = sum(-2 * (np.exp(1j * g * np.log(x)) / (0.5 + 1j * g)).real for g in G)
            np.testing.assert_allclose(P[i], w, atol=1e-14)
            np.testing.assert_allclose(Q[i], np.diff(w * np.sqrt(x)), atol=1e-13)

    def test_fields(self):
        r = 99
        p, w = lv.arithmetic((2 * r + 1) ** 2 + 1)
        G = np.arange(14 * 8).reshape((14, 8)) + 20.0
        data = experiment(r, r, G, p, w)
        for c in (1, 2):
            self.assertGreater(data[c, "triple"][0, 0], 0)
            np.testing.assert_allclose(data[c, "prime"][4:], data[c, "odd"][4:])
            self.assertLess(data[c, "odd"][0, 0], data[c, "prime"][0, 0])
