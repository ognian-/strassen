"""Independent high-precision differences at fixed first allocations."""

import json
from fractions import Fraction
from unittest import TestCase

from mpmath import mp

from composition.campaign59 import ARCHIVE


class Curvature(TestCase):
    def test_cells(self):
        D = json.loads((ARCHIVE / "hiddenfv.json").read_text())
        self.assertEqual(D["denominator"], 100000)
        start = 60000
        for a, b in D["cells"]:
            self.assertEqual(a, start)
            self.assertGreater(b, a)
            start = b
        self.assertEqual(start, 90000)
        with mp.workdps(55):
            pos = Fraction(9, 10)

            def val(x):
                return mp.mpf(x.numerator) / x.denominator

            for record in D["high"]:
                a, b, k, r = map(Fraction, record)
                self.assertEqual(a, pos)
                self.assertGreater(b, a)
                for t in (a, b):
                    s = val(t)
                    j = (1 - k) / (2 - k)
                    rows = [
                        [1, k, k / 2, k * r],
                        [1 - k, (1 - k) / 2, j, j, (1 - k) * r],
                        [Fraction(1, 2), 1 - j, 1 - j, 1, r],
                        [1 - r],
                    ]
                    cost = sum(sum(val(x) ** (1 / s) for x in row) ** s for row in rows)
                    self.assertLessEqual(
                        cost, mp.mpf("2.4506") ** (1 - s) * 7**s + mp.mpf("1e-49")
                    )
                pos = b
            self.assertEqual(pos, 1)

    def test_constrained_entropy(self):
        with mp.workdps(62):

            def log(x):
                return mp.log(x) / mp.log(2)

            def l(x):
                return x * log(x)

            def h(x, y):
                return l(x + y) - l(x) - l(y)

            def verify(theta):
                s = mp.mpf(theta)
                w = 1 - s
                K = 2 / (1 + 2**s)
                D = 2 ** (1 / s)
                A = (1 + 2**s) ** (1 / s)
                g = A + D + 1
                t = 2 ** (-1 / w)
                L = [(u * (1 - t) / g) ** w for u in [A, D, 1, A / 2, A / 2, D]] + [
                    t**w
                ] * 2
                a, b, c, d, e, f, u, v = [p / sum(L) for p in L]
                rate = (t * g / ((1 - t) * D)) ** s
                x = u * (1 - rate)
                q = (d + e) * (1 - K) / (2 - K)
                z = c / 2 + d + e - q + f + v
                self.assertLess(abs(z - mp.mpf("0.5")), mp.mpf("1e-55"))

                # Impose last information equality numerically. Do not use
                # any formula for the derivatives of the implicit map.
                def second(da, dv):
                    need = (
                        h(x, x)
                        + h(a + da, b - da)
                        - h(a, b)
                        + h(v + dv, f - dv)
                        - h(v, f)
                    )
                    y = mp.findroot(lambda Y: h(x, Y) - need, x, solver="newton")
                    return h(a + da, q) + h(z - y, x + y) - h(y, v + dv - y)

                step = mp.mpf("1e-13")

                def curve(i, j):
                    p, m = second(i * step, j * step), second(-i * step, -j * step)
                    self.assertLess(abs((p - m) / step), mp.mpf("1e-16"))
                    return w * mp.log(2) * (p + m - 2 * second(0, 0)) / step**2

                l1, l2 = curve(1, 0), curve(0, 1)
                cross = (curve(1, 1) - l1 - l2) / 2
                self.assertLess(max(l1, l2), -6)
                self.assertGreater(l1 * l2 - cross**2, 50)

            for theta in ["0.6", "0.625", "0.72", "0.82", "0.873", "0.9"]:
                verify(theta)
