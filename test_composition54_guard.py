from collections import defaultdict
from fractions import Fraction as Q
from itertools import pairwise, product
from unittest import TestCase

from composition.collatz_fractal import offset, peak, walk, word
from composition.fiftyfour import defects, spacing
from composition.fiftyfour.common import past


class GuardCheck(TestCase):
    def test_rounding(self):
        # Inductive check in rational units of q and unscaled D.
        scale = defects.SCALE
        z = {
            (d, Q(p, 3 ** max(0, -d)), g, h): Q(q, scale)
            for (d, p, g, h), q in defects.closure().items()
        }
        self.assertLess(z[0, 0, 1, 0], 1)
        alpha = Q(31, 10) * Q(38, 39) ** 6 * Q(18, 19) ** 6
        for g, h in product(range(2), range(4)):
            for p in range(-8, 0):
                self.assertLessEqual(z[0, p, g, h], 1 - p)
            for p in range(1, 30):
                bound = Q(1, 2) + p / alpha
                if h >= 2 and bound < 10:
                    self.assertLessEqual(z[0, p, g, h], max(2 - g, bound))
        for (d, D, g, h), q in z.items():
            if d == 0:
                self.assertLess(2 * D, Q(31, 10) * (2 * q - 1))
                self.assertLessEqual(D, [0, 2, 18, 20][h])
                if h == 1:
                    self.assertLessEqual(2 * D, 2 * (2 * q - 1))
            for b, c in product(range(2), repeat=2):
                new = d + c - b
                r = (2 * q + b) / 3**b
                if r >= 10:
                    continue
                delta = (2 * D + Q(3) ** d * c - b) / 3**b
                p = delta * 3 ** max(0, -new)
                if p.denominator != 1:
                    continue
                if new < 0 and (new < -5 or p <= 0 or p % 3 == 0):
                    continue
                key = (new, delta, b, min(3, h + int(not b + g)))
                self.assertLessEqual(z[key], max(2 - b, r))

    def test_literals(self):
        # Enumerate independently by end residues and total counts.
        for n in range(1, 14):
            starts = defaultdict(list)
            for v in range(1, (1 << n) + 1):
                X = walk(v, n)
                w = word(X)
                s = sum(w)
                starts[X[-1]].append(v)
                self.assertEqual(2**n * X[-1][0], 3**s * v + offset(w))
            for group in starts.values():
                for v in group:
                    w = word(walk(v, n))
                    if peak(w) > 10:
                        continue
                    k = sum(x + y == 0 for x, y in pairwise(w))
                    self.assertLessEqual(v - min(group), [0, 2, 18, 20][min(3, k)])
                    if k == 0:
                        self.assertEqual(v, min(group))
        for z in past(54, "defects")["witnesses"]:
            x, y = z["starts"]
            w, c = z["words"]
            self.assertEqual(walk(x, len(w))[-1][0], walk(y, len(c))[-1][0])
            self.assertEqual(x - 3 ** z["extra"] * y, z["offset"])

    def test_upper(self):
        X = past(54, "spacing")
        for a, b, n, x, y, d, g in X["amplify"]:
            u = walk(int(x), n)
            v = walk(int(y), n)
            self.assertEqual(u[-1], v[-1])
            self.assertEqual(int(d), (1 << (3 * b)) - 5)
            self.assertEqual(peak(word(u)) - 10, Q(g))
        z = X["first"][0]
        self.assertEqual((z["n"], z["d"]), (26, 4))
        for k in range(8, 41):
            tail = spacing.modified(k)
            self.assertTrue(tail.startswith("101") and "00" not in tail)
            self.assertEqual(spacing.family(k)[1]["n"], len(tail) + 3 * k + 2)
