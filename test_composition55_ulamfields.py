"""Direct half-site sums and exact-occupancy checks for the Ulam prediction panel."""

import cmath
import json
from itertools import product
from math import gcd, log, log1p, pi, prod, sqrt
from unittest import TestCase

import numpy as np
from sympy import primerange

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import ulamfields as u


class Fields(TestCase):
    def test_wave_and_layout(self):
        data = u.read(ARCHIVE)
        r = 60
        start = (2 * r - 1) ** 2
        stop = (2 * r + 1) ** 2 + 1
        p, w = u.arithmetic(stop)
        direct = np.zeros(stop + 1)
        for q in primerange(2, stop + 1):
            t = q
            while t <= stop:
                direct[t] = log(q)
                t *= q
        np.testing.assert_allclose(direct, w, atol=1e-14)
        z, step = u.waves(start, 8 * r, u.blind(data, "fixed"), data["hidden"])
        rows = data["fixed"]["panels"]

        def value(x, name):
            return -2 * sum(
                (cmath.exp(1j * float(g) * log(x)) / (0.5 + 1j * float(g))).real
                for g in rows[name]
            )

        for c in (1, 2):
            n, a, _, ix, b, _, y, res = u.geometry(r, c, p, w, w[: start + 1].sum())
            self.assertEqual(sorted(ix), list(range(8 * r)))
            np.testing.assert_array_equal(n[ix] % 30, n % 30)
            np.testing.assert_array_equal(a[ix], a)
            for i in [0, r - 1, r, 3 * r, 8 * r - 1]:
                j = int(n[i])
                x = j + 0.5
                smooth = x - log(2 * pi) - log1p(-1 / x**2) / 2
                self.assertAlmostEqual(y[i], (sum(direct[: j + 1]) - smooth) / sqrt(x))
                wheel = sum(3.75 * int(gcd(t, 30) == 1) - 1 for t in range(1, j + 1))
                self.assertAlmostEqual(res[i], y[i] - wheel / sqrt(x))
                self.assertEqual(b[i], 3.75 * int(gcd(j, 30) == 1))
                for k, name in enumerate(u.NAMES, -5):
                    self.assertAlmostEqual(z[k, c + i], value(x, name))
                    inc = value(x, name) * sqrt(x) - value(x - 1, name) * sqrt(x - 1)
                    self.assertAlmostEqual(step[k, c + i - 1], inc)

    def test_expected_counts(self):
        rng = np.random.default_rng(550055)
        q = rng.random((5, 6, 9))
        q[0] = 0
        q[:, 4:, 2] = 0
        target = np.zeros((5, 20))
        for s, col in product(range(5), range(9)):
            for i, t in enumerate(u.TRIPLES):
                target[s, i] += prod(
                    a if k in t else 1 - a for k, a in enumerate(q[s, :, col])
                )
        np.testing.assert_allclose(target, u.triples(q), rtol=1e-12)

    def test_energy(self):
        rng = np.random.default_rng(55)
        z, y = rng.random((37, 100)), rng.random(100)
        classes = np.arange(len(y)) % 3
        for centred in (False, True):
            d = {}
            u.sliced(d, ("control",), z, y, classes, centred)
            for i in (0, 1):
                take = classes == i
                error = z[:, take] - y[take]
                if centred:
                    error -= error.mean(axis=1, keepdims=True)
                a, b = d["control", i]
                np.testing.assert_allclose(
                    a[0] - 2 * a[1:] + b[1:], (error**2).sum(axis=1)
                )

    def test_reverse(self):
        data = u.read(ARCHIVE)
        raw = json.loads((ARCHIVE / "ulamfields.json").read_text())
        tasks = 0
        for group in raw["results"].values():
            for rows in group.values():
                for x in rows.values():
                    tasks += 1
                    test = x["reverse"]
                    winners = [
                        int(np.argmax(q)) == perm.index(0)
                        for q, perm in zip(
                            test["blind_scores"], data["hidden"], strict=True
                        )
                    ]
                    self.assertEqual(sum(winners), test["wins"])
                    gain = x["primary"][-1]
                    self.assertEqual(
                        test["clears"],
                        sum(winners) >= 7 and gain[0] > max(0, *gain[1:]),
                    )
        self.assertEqual(tasks, 80)
        tied = [[1] * 4 for _ in range(8)]
        self.assertEqual(u.rank_blind(tied, data["hidden"])["wins"], 0)
