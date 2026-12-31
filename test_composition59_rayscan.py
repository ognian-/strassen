"""Independent checks for the scaled threshold inverses."""

from fractions import Fraction as F
from itertools import pairwise, product
from unittest import TestCase

from composition.fortyseven.common import past


def miss(i, j, k, t=F(1)):
    return max(0, 1 - i * t) * max(0, 1 - j * k * t)


def simpson(i, j, k, low, high, mix=False):
    points = sorted({F(0), F(1, i), F(1, j * k), low, high})

    def f(t):
        return miss(i, j, k, t) * (t + F(1, 2) if mix else 1)

    return sum(
        (b - a) * (f(a) + 4 * f((a + b) / 2) + f(b)) / 6
        for a, b in pairwise(points)
        if low <= a < b <= high
    ) / (high - low)


class Rays(TestCase):
    def test_paired(self):
        for k, r, s, g, _ in past(59, "rayscan")["paired"]:
            k = F(k)
            for d, reply in ((-1, r), (1, s)):
                t = F()
                a, l = [0, 0, 0, -1, 1], [1, -2, 1, 0, 0]
                for i, j in product(range(5), repeat=2):
                    t += simpson(i + 1, j + 1, k, F(0), F(1)) * F(
                        4 + d * (a[i] * l[j] + l[i] * a[j]), 100
                    )
                self.assertEqual(t, F(reply[0]))
                self.assertEqual(sum(map(F, reply)), 1)
            self.assertEqual(F(s[0]) - F(r[0]), F(g))

    def test_mixtures(self):
        from composition.context.green_check import contrast, elimination

        for mode in ["one_bit", "mixed"]:
            rows = []
            data = past(59, "rayscan")["plans"][mode]
            for p in data["settings"]:
                if mode == "mixed":
                    rows.append(
                        contrast(
                            lambda i, j, k=F(p): simpson(i, j, k, F(0), F(1), True)
                        )
                    )
                else:
                    k, t = map(F, p)
                    for a, b in [(F(), t), (t, F(1))]:
                        rows.append(
                            contrast(lambda i, j, k=k, a=a, b=b: simpson(i, j, k, a, b))
                        )
            self.assertEqual(elimination(rows)[1], F(data["conditional"]))

    def test_held(self):
        # Independent series for the mixed law with geometric tail below 2^-80.
        from decimal import Decimal as D
        from decimal import localcontext

        data = past(59, "rayscan")["held"]
        with localcontext() as ctx:
            ctx.prec = 45

            def x(s):
                a = F(s)
                return D(a.numerator) / D(a.denominator)

            def value(i, j):
                a, b = sorted([i, j])
                v = 1 / (2 * b)
                return sum(
                    v**k * (1 - D(k) / (k + 2) * a / b) / (k + 1) for k in range(1, 82)
                )

            for k, obs in zip(data["slopes"], data["samples"], strict=True):
                z = (
                    sum(
                        n * value(x(i), x(k) * x(j))
                        for (i, j), n in zip(
                            data["atoms"], data["population"], strict=True
                        )
                    )
                    / data["den"]
                )
                self.assertEqual(obs, round(z * 10**15))
