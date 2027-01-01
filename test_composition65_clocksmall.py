"""Cross-check clock certificates against physical walks and direct interpolation."""

import json
import unittest
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path

from composition.sixtyfive import clocksmall as model

DATA = Path(__file__).parent / "artifacts/campaign65/clocksmall.json"


def difference(m, h, count):
    # Per pair of steps apply an extra m. Root waits contribute one,
    # every down step contributes m, with m+1 at the first tree edge.
    loop = [1] + [0] * h
    tree = loop.copy()
    for i in range(2 * (h + count)):
        loop = [loop[0] + loop[1]] + [
            m * loop[j - 1] + (loop[j + 1] if j < h else 0) for j in range(1, h + 1)
        ]
        tree = [tree[1]] + [
            (m + (j == 1)) * tree[j - 1] + (tree[j + 1] if j < h else 0)
            for j in range(1, h + 1)
        ]
        if i % 2 and i // 2 >= h:
            a, b = divmod(loop[0] - tree[0], m**h)
            assert b == 0
            yield a


def values(s, count):
    # Recurrence for D at depth one from the two loop eigenvalues.
    y = [Q(0), Q(0)]
    while len(y) <= count:
        y.append((2 + s) * y[-1] - y[-2] + s * (1 + s) ** (len(y) - 2))
    return y


def readings(data, n, b, d, alpha, beta):
    x, y, z = (data[n + i] for i in (0, b, b + d))
    left = (y - x) / b
    right = (z - y) / d
    q = (d * left + b * right) / (b + d)
    c = 2 * (right - left) / (b + d)
    return 2 * y * c + c * c / 4 - q * q, (y + (alpha * q + beta * c) / 6) ** 2


class TestClockSmall(unittest.TestCase):
    def test_artifact(self):
        self.assertEqual(
            json.loads(DATA.read_text()), json.loads(json.dumps(model.run()))
        )

    def test_walks(self):
        for m in (2, 4, 8, 16, 32, 64, 128):
            f = list(difference(m, 2, 80))
            self.assertEqual(model.residues(m), [x % 32 for x in f[:48]])
            self.assertEqual([x % 32 for x in f[8:48]], [x % 32 for x in f[40:80]])
            d = values(Q(1, m), 20)
            self.assertEqual(
                list(difference(m, 1, 19)),
                [d[i] * m ** (i - 1) for i in range(2, 21)],
            )

    def test_differences(self):
        for b, d, a, beta, u, v, ratio in model.CASES:
            for r in (Q(1, 30), Q(1, 2), Q(u, v)):
                s = r * r / (1 + r)
                t = 1 + r + r * r
                bases = [1, t, (1 + r) ** 2, t**2, t * (1 + r) ** 2, (1 + r) ** 4]
                sample = values(s, 36)
                initial = [[], []]
                for n in range(2, 32):
                    f, g = readings(sample, n, b, d, a, beta)
                    self.assertLess(4 * s * g, 5 * f)
                    self.assertLess(5 * f, 4 * ratio * s * g)
                    if n < 9:
                        p = 12 * b * d * (b + d) * (2 + r) * (1 + r) ** (n + b + d)
                        initial[0].append(p * p * (1 + r) * f)
                        initial[1].append(p * p * r * r * g)
                for series, terms in zip(
                    initial, model.forms(b, d, a, beta), strict=True
                ):
                    for row, root in zip(model.differences(terms), bases, strict=True):
                        self.assertEqual(
                            series[0], sum(c * r**i for i, c in enumerate(row))
                        )
                        series = [y - root * x for x, y in pairwise(series)]
                    self.assertEqual(series, [0])

    def test_wide_gap_control(self):
        d = values(Q(1, 2), 18)
        self.assertLess(readings(d, 2, 3, 1, -5, 0)[0], 0)
        self.assertEqual(d[6] / d[5], Q(1001, 440))
        self.assertLess(d[18] / d[17], Q(33, 16))
        self.assertLess(values(Q(1, 4), 6)[6] / values(Q(1, 4), 6)[5], 2)


if __name__ == "__main__":
    unittest.main()
