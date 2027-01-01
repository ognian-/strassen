import json
import unittest
from fractions import Fraction
from math import atan2, degrees, lcm, sqrt
from pathlib import Path

from composition.sixtytwo.angular import fits


def expanded(p, w, size):
    a, b = (
        (atan2(2, 3), atan2(sqrt(3), 7))
        if p == 13
        else (atan2(1, 6), atan2(3 * sqrt(3), 11))
    )
    return sorted(
        (sgn * degrees(angle) + step * i) % 180
        for angle, step, f in [(a, 90, w), (b, 60, 1 - w)]
        for i in range(180 // step)
        for sgn in [-1, 1]
        for _ in range(int(size * f * step / 360))
    )


class Angular(unittest.TestCase):
    def test_explicit_couplings(self):
        data = json.loads(
            (Path(__file__).parent / "artifacts/campaign62/angular.json").read_text()
        )
        self.assertEqual(len(data), 10)
        for d in data:
            u, v = map(Fraction, d["weights"])
            n = 12 * lcm(u.denominator, v.denominator)
            x, y = expanded(d["p"], u, n), expanded(d["q"], v, n)
            self.assertEqual((len(x), len(y)), (n, n))

            def cost(k, x=x, y=y, n=n, d=d):
                diff = [x[i] - y[(i + k) % n] - 180 * ((i + k) // n) for i in range(n)]
                if d["independent_zeroes"]:
                    return (max(diff) - min(diff)) / 4
                return max(abs((t + 90) % 180 - 90) for t in diff) / 2

            self.assertAlmostEqual(min(map(cost, range(n))), float(d["degrees"]), 7)
            a, b = d["cosine"]
            scale = 256 * d["p"] * d["q"]
            norm = Fraction(
                16 * (a * a - 3 * b * b) ** 2,
                scale ** (4 if d["independent_zeroes"] else 2),
            )
            self.assertGreater(norm.denominator, 1)

    def test_diagonal_only(self):
        identity = [1 << i for i in range(10)]
        self.assertIsNone(fits(identity, "change"))
        self.assertEqual(fits([1023] * 10, "change"), (0, 1))

    def test_grid_prices(self):
        path = Path(__file__).parent / "artifacts/campaign62/law.json"
        data = json.loads(path.read_text())
        for p, a, b in [("13", 1, 2), ("37", 3, 8)]:
            self.assertEqual(data[p]["prices"], [1 + a * n // b for n in range(1, 65)])
            self.assertEqual(len(data[p]["polygons"]), 6 if p == "13" else 2)
