"""Spectral continuation, chart collapse, exact arithmetic and noisy power checks."""

import json
from itertools import product
from unittest import TestCase

import mpmath as mp
import numpy as np
from sympy import primerange

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import ulamsigns as u


def trajectory(word):
    return [v for s in word for v in [1, 1 + s + 2j, 1 - s - 2j, 1]] + [-4 * len(word)]


class Signs(TestCase):
    def test_exact_powers(self):
        for k in range(1, 8):
            words = list(product((-1, 1), repeat=k))
            ids = {w: j for j, w in enumerate(words)}
            V = np.array(list(map(trajectory, words)))
            # DFT on the closed period, independent of the lag test.
            Z = abs(np.fft.fft(V, axis=1)) ** 2
            for i, w in enumerate(words):
                partners = set(np.flatnonzero(np.max(abs(Z - Z[i]), axis=1) < 1e-8))
                self.assertEqual(partners, {i, ids[tuple(-x for x in w[::-1])]})
            self.assertEqual(len({u.rational_power(v, 2 * k) for v in V}), 2**k)
            y = abs(V @ u.code(k)) ** 2
            self.assertTrue(np.all(np.diff(y) > 2 ** (1 - k)))
            Y = V @ u.reference(k)
            self.assertLess(float(np.ptp(Y.real)), 1e-12)
            np.testing.assert_allclose(np.diff(Y.imag), 2 ** (3 - k))

    def test_leading_coefficient(self):
        for k in (3, 4):
            words = list(product((-1, 1), repeat=k))
            V = np.array(list(map(trajectory, words)))
            for i, w in enumerate(words):
                for j, q in enumerate(words[:i]):
                    diff = np.flatnonzero(np.array(w) != np.array(q))
                    d = max(4 * k - 1 - 4 * diff[0], 4 * diff[-1] + 2)
                    C = np.correlate(V[i], V[i], "full") - np.correlate(
                        V[j], V[j], "full"
                    )
                    self.assertEqual(np.flatnonzero(C)[-1], 4 * k + d)
                    self.assertIn(C[4 * k + d], (2, -2, 8 * k, -8 * k))

    def test_indices(self):
        for word in product((-1, 1), repeat=3):
            _, _, V = u.geometry(word)
            self.assertEqual(trajectory(word), V.tolist())
            ids, _, X = u.geometry(word, [0, 2])
            self.assertEqual([X[1], X[2], X[9], X[10]], [0, 2, 0, 2])
            self.assertEqual(len(set(ids)), 11)
            self.assertAlmostEqual(sum(abs(X)), sum(abs(V)) - 4 * np.sqrt(2))

    def test_certificates(self):
        data = json.loads((ARCHIVE / "ulamsigns.json").read_text())
        for n in (3, 5, 7, 9):
            q = data["lengths"][str(n)]
            self.assertEqual(
                q["even_erased"][0], 2 ** (n - 1) * (2 ** ((n + 1) // 2) - 1)
            )
            self.assertEqual(
                q["even_erased"][1], 0 if n % 4 == 3 else 2 ** (n // 2 + (n + 1) // 4)
            )
            for key, rows in q["panels"]["prime"].items():
                if key == "curvature":
                    continue
                for r in rows:
                    self.assertEqual(r[-3:], [0] * 3)
            for key, row in q["prices"]["one_angle"].items():
                t = int(key)
                gap, i, j, x = row[0]
                with mp.workdps(180):
                    z = mp.mpc(1, t) / mp.mpc(1, -t)

                    def val(a, z=z, n=n):
                        w = tuple(int(x) * 2 - 1 for x in format(a, f"0{n}b"))
                        return (
                            abs(sum(y * z**i for i, y in enumerate(trajectory(w)))) ** 2
                        )

                    actual = abs(val(i) - val(j))
                    self.assertLess(
                        abs(actual * (1 + t * t) ** (4 * n) - int(gap)), mp.mpf("1e-60")
                    )
                    self.assertAlmostEqual(
                        x, float(actual / (n * (8 + 2 * mp.sqrt(2))) ** 2), places=11
                    )

    def test_nearest_high_precision(self):
        row = json.loads((ARCHIVE / "ulamsigns.json").read_text())["lengths"]["9"][
            "panels"
        ]["prime"]
        primes = list(primerange(2, 2000))
        labels = [primes[28 * j + i] for j in range(9) for i in [0, 1, 13, 27]] + [
            primes[252]
        ]
        z = json.loads((u.PILOT / "waves.json").read_text())["gamma"]
        with mp.workdps(50):
            for t in (6, 26):
                gap, i, j, *_ = row[f"{t}/true"][0]

                def power(a, g):
                    y = trajectory(tuple(int(c) * 2 - 1 for c in format(a, "09b")))
                    return (
                        abs(
                            sum(
                                v * mp.power(label, 1j * g)
                                for v, label in zip(y, labels, strict=True)
                            )
                            / (9 * (8 + 2 * mp.sqrt(2)))
                        )
                        ** 2
                    )

                D = sum(
                    (power(i, mp.mpf(g)) - power(j, mp.mpf(g))) ** 2
                    for g in z[t - 1 : t + 4]
                )
                self.assertAlmostEqual(gap, float(mp.sqrt(D)), places=12)
