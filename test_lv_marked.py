"""Independent checks for periodic spiral phases and the polynomial return."""

import json
import unittest
from itertools import product
from pathlib import Path

import mpmath as mp
import numpy as np

from composition.lv_pilot import bending, crossing, marked

BASE = Path(__file__).parent / "artifacts/campaign55_pilot"


def read(name):
    return json.loads((BASE / f"{name}.json").read_text())


def tree_mean(w, t):
    # Literal backward tree on a quadrature circle. No formal transfer code.
    z = np.exp(2j * np.pi * np.arange(32) / 32)
    weights = np.ones(len(z))
    for c in reversed(w):
        weights = weights / np.abs(1 - t * c / z)
        a = np.sqrt(z - t * c)
        z = np.concatenate((a, -a))
        weights = np.tile(weights, 2)
    return weights.mean()


def log_multiplier(w, t):
    # Continue the repelling point backwards with the branch near +1.
    z = mp.mpc(1)
    for _ in range(50):
        for c in reversed(w):
            z = mp.sqrt(z - t * c)
    initial = z
    ans = mp.mpc(0)
    for c in w:
        ans += mp.log(2 * z)
        z = z * z + t * c
    assert abs(z - initial) < 1e-40
    return ans


class TestPeriodic(unittest.TestCase):
    def test_schedules(self):
        for k in range(1, 6):
            for signs in product([-1, 1], repeat=k):
                _, v = marked.path(signs)
                steps = []
                for x in signs:
                    steps.extend((1, 1 + x + 2j, 1 - x - 2j, 1))
                self.assertEqual(list(v), steps + [-4 * k])
                self.assertAlmostEqual(abs(v).sum(), k * (8 + 2 * 2**0.5))

    def test_crossing(self):
        self.assertEqual(read("crossing"), crossing.run())
        with mp.workdps(48):
            y = mp.zetazero(2).imag
            self.assertTrue(mp.mpf("21.021") < y < mp.mpf("21.023"))
            for entry in read("crossing")["real_part"]:
                _, v = marked.path([entry["sign"]])
                for x in (mp.mpf("21.021"), y, mp.mpf("21.023")):
                    s = sum(
                        c * mp.power(p, mp.mpc(0, x))
                        for c, p in zip(
                            map(complex, v), [2, 3, 43, 107, 109], strict=True
                        )
                    )
                    lo, hi = entry["interval_times_1000"]
                    self.assertTrue(lo < 1000 * s.real < hi)

    def test_dimension_band(self):
        for entry in read("crossing")["cubic_real"]:
            _, v = marked.path([entry["sign"]])
            lo, hi = entry["interval_times_1000"]
            for x in (14.134724, 14.134726, float(mp.zetazero(1).imag)):
                w = v * np.exp(1j * x * np.log([2, 3, 43, 107, 109]))
                self.assertTrue(lo < 1000 * marked.moment(w).real < hi)

    def test_repeated_factors(self):
        labels = np.array([2, 2, 2, 3, 5])
        p = marked.powers
        g = np.array([0.0, 1.0, 14.1])
        a, b = (marked.path([s])[1] for s in (-1, 1))
        np.testing.assert_allclose(p(a, labels, g), p(b, labels, g))
        labels = np.array([2, 3, 43, 107, 109])
        gamma = 2 * np.pi / np.log(43 / 3)
        np.testing.assert_allclose(p(a, labels, [gamma]), p(b, labels, [gamma]))

    def test_partner_counts(self):
        for case in read("marked")["catalogues"]:
            k = case["switches"]
            fixed = 2 ** (k // 2) if k % 2 == 0 else 0
            self.assertEqual(2 * case["partner_pairs"], 2**k - fixed)
            for name in ("prime", "index"):
                for r in case[name]["panels"].values():
                    self.assertGreater(r["joint"]["all"]["minimum"], 0)

    def test_jet(self):
        with mp.workdps(60):
            for c in read("marked")["original"]:
                v = marked.path([c["sign"]])[1]
                for r in c["cases"]:
                    w = [
                        complex(a) * mp.power(n, mp.mpc(0, r["frequency"]))
                        for a, n in zip(v, [2, 3, 43, 107, 109], strict=True)
                    ]
                    h = mp.mpf("1e-14")
                    slope = (log_multiplier(w, h) - log_multiplier(w, -h)) / (2 * h)
                    self.assertLess(abs(slope + sum(w)), mp.mpf("1e-24"))
                    self.assertLess(
                        abs(slope - complex(*r["log_multiplier_derivative"])), 1e-12
                    )

    def test_quadratic_tree(self):
        for w in ([1 + 1j, -0.25j, 2], [1, 2j, 2 - 2j, 1, -4], [1, 2 + 2j, -2j, 1, -4]):
            # Ratio of the normalized totals for two and one traversals.
            def ratio(t, w=w):
                return tree_mean(w + w, t) / tree_mean(w, t)

            h = 0.001

            def cubic(delta, ratio=ratio):
                return (ratio(delta) - ratio(-delta)) / (2 * delta**3)

            q2 = (ratio(h) + ratio(-h) - 2) / (2 * h**2)
            q3 = (4 * cubic(h) - cubic(2 * h)) / 3
            self.assertAlmostEqual(q2, sum(abs(x) ** 2 for x in w) / 4, delta=0.00015)
            expected = (
                3
                / 8
                * sum(
                    (x * x * y.conjugate()).real
                    for x, y in zip(w, w[1:] + w[:1], strict=True)
                )
            )
            self.assertAlmostEqual(q3, expected, delta=2e-6)
            self.assertAlmostEqual(q3, bending.new_period(w)[3].real, delta=2e-6)


if __name__ == "__main__":
    unittest.main()
