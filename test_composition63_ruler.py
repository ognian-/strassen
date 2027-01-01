from fractions import Fraction as Q
from itertools import combinations
from math import gcd
from unittest import TestCase

from composition.sixtyone.calibrations import old
from composition.sixtythree.ruler import CASES, I, det, pair, reading


def minus(a, b):
    return tuple(x - y for x, y in zip(a, b, strict=True))


def scaled(c, v):
    return tuple(c * x for x in v)


class Quartic(TestCase):
    def test_signed_centroid(self):
        for R in combinations(range(-4, 5), 4):
            W = reading(R)
            self.assertEqual(W, (0, 1, 0))
            calibrated = {}
            for j in (1, 2, 3):
                k, l = sorted(set(I) - {0, j})
                p, q = pair(0, j), pair(k, l)
                x, y, z = [
                    scaled(3 + j + i, reading(R, a))
                    for i, a in enumerate((p, q, tuple(p[t] for t in q)))
                ]
                # Calibrate with the projective dependence, then take differences.
                if d := det(x, y, z):
                    u = minus(scaled(det(W, y, z) / d, x), W)
                    v = minus(scaled(det(x, W, z) / d, y), W)
                    self.assertEqual(u, minus(reading(R, p), W))
                    self.assertEqual(v, minus(reading(R, q), W))
                    calibrated[0, j] = u
                    calibrated[k, l] = v
            if R[0] == -R[3] and R[1] == -R[2]:
                self.assertFalse(calibrated)
                continue
            self.assertGreaterEqual(len(calibrated), 4)
            cycle = [0, min(k for j, k in calibrated if not j)]
            last = sorted(k for j, k in calibrated if not j)[1]
            cycle.append(next(i for i in I if i not in cycle + [last]))
            cycle.append(last)
            u, v, s, t = [
                calibrated[tuple(sorted((cycle[j - 1], cycle[j])))] for j in range(4)
            ]
            d = det(u, v, s)
            self.assertTrue(d)
            X = [(0, 0, 0)]
            for a, b in [(det(u, t, s) / d, v), (det(u, v, t) / d, s), (-1, t)]:
                X.append(minus(X[-1], scaled(a, b)))
            C = [sum(c) / 4 for c in zip(*X, strict=True)]
            self.assertEqual(
                [(x[1] - C[1]) / (x[0] - C[0]) for x in X], [R[k] for k in cycle]
            )

    def test_last_exchange(self):
        a = (28, -7, 14, -14)
        b = (13, -52, 26, -26)
        for j in (1, 2, 3):
            self.assertEqual(reading(a, pair(0, j)), reading(b, pair(0, j)))
        self.assertNotEqual(reading(a, pair(1, 2)), reading(b, pair(1, 2)))
        c, d = (1, 3, -1, -3), (-3, -1, 3, 1)
        seen = set()
        for p, q in ((a, b), (c, d)):
            diff = [
                {x, y}
                for x, y in combinations(I, 2)
                if reading(p, pair(x, y)) != reading(q, pair(x, y))
            ]
            self.assertEqual(len(diff), 2)
            seen.add(len(set.intersection(*diff)))
        self.assertEqual(seen, {0, 1})

    def test_star_control(self):
        z = old(63, "ruler")
        self.assertEqual(
            [x[-2:] for x in z["orders"]], [[6, 3], [12, 12], [24, 24], [6, 3], [6, 3]]
        )
        for i, r in enumerate(CASES):
            self.assertEqual(list(map(str, reading(r, pair(0, 1)))), z["orders"][i][1])

    def test_height(self):
        z = old(63, "ruler")["height"]
        self.assertEqual(z["winner"], "2112082/2112067")
        for j, n, b in z["fractions"]:
            self.assertLess(n - 1, j * Q(z["lower"]))
            self.assertGreaterEqual(n, j * Q(z["lower"]))
            self.assertEqual(Q(b), Q((n + j) ** 2 + n * n, j * (2 * n + j)))
            self.assertEqual(Q(b) <= 140805, j == 15)
        self.assertEqual(gcd(n, j), 1)
        self.assertTrue(all(Q(r[1]) < 140805 for r in z["replays"]))
