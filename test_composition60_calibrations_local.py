"""Direct checks of the marked Weyl product, closure periods and metric normal."""

import unittest
from fractions import Fraction as Q
from itertools import pairwise, product
from math import prod, sqrt

from composition.fiftynine.jacobi import area, matrix
from composition.fiftynine.twisted import H, S, T, original
from composition.fortyseven.common import past
from composition.sixty.calibrations_local import rank


class Marked(unittest.TestCase):
    def test_action(self):
        G, P, *_ = original()
        self.assertEqual((G[T][T], G[S][S]), (H, 0))
        data = past(60, "calibrations_local")["arrows"]
        for g, d, prices in data["repeated"]:
            # Binary cumulative conjugation by direct permutation of all 64 entries.
            columns = [0] * 64
            h = 0
            for n, p in enumerate(prices, 1):
                for i, j in product(range(8), repeat=2):
                    columns[8 * i + j] ^= 1 << (8 * P[h][i] + P[h][j])
                self.assertEqual(rank(columns), p)
                h = G[g][h]
                self.assertEqual(P[h] == list(range(8)), n % d == 0)
        self.assertEqual(
            [x[-3] for x in data["paths"]], [64, 48, 40, 31, 21, 10, 6, 3, 1, 0] * 2
        )
        for tag, hist, orders in data["signs"]:
            self.assertEqual([n for _, n in hist], [2048] * 4)
            self.assertEqual(orders[6], 4 if tag == "historical" else 2)

    def test_displaced(self):
        d = past(60, "calibrations_local")["braid"]
        M = [matrix(w) for w, *_ in past(59, "colourcheck")["quartet"]["readings"]]
        self.assertEqual(sum(m for _, m in d["masks"]), 13**4)
        self.assertEqual([m for S, m in d["masks"] if S.bit_count() == 2], [156] * 6)
        H = dict(d["witnesses"])
        for mask in [3, 5]:
            (a, b), (u, v), c, read, rev = H[mask]
            self.assertEqual(rev, 0)
            for x in range(13):
                phase = b * (2 * x - 2 * u - a) + v * (2 * x - u)
                flat = (b + v) * (2 * x - a - u)
                self.assertEqual((phase - flat) * 7 % 13, c)
            self.assertEqual(
                read, [area(Mi, ((a + u) % 13, (b + v) % 13), 13) for Mi in M]
            )
            for i, t in enumerate(read):
                for w in range(1, 13):
                    self.assertEqual((t + c) * w % 13 == 0, bool(mask >> i & 1))
                    self.assertNotEqual((t - c) * w % 13, 0)
        self.assertEqual(len(d["pairs"]), 12)
        self.assertEqual(dict(d["fibres"]), {1: 13, 2: 12, 3: 48, 4: 96})

    def test_metrics(self):
        five, six = past(60, "calibrations_localmetric")
        for d in [five, six]:
            m = d["m"]
            self.assertEqual(
                sorted({x for _, x in d["orbit"]}),
                list(range(10)) if m == 5 else [0, 4, 8],
            )
            for r, h, _ in d["retained"]:
                self.assertEqual(r, [7, 10, 12, 12, 13] if m == 5 else [7, 10, 13])
                self.assertLessEqual(max(h[:16]), 70)
                self.assertLessEqual(max(h[16:]), 54)
            self.assertLess(max(d["fresh"][0]), 100)
        self.assertEqual(
            [x[-1] for x in five["tolerance"]], [[False] * 2] * 3 + [[True] * 2] * 2
        )
        self.assertEqual(
            [x[-1] for x in six["tolerance"]],
            [[False] * 2] * 3 + [[False, True], [True, True]],
        )
        for t in (11 / 10000, 31 / 10000, 1 / 16):
            vals = []
            for x, y, z in product((-1, 1), repeat=3):
                r = (x + y + z) / 3
                a = (2 * x - y - z) / (3 * t)
                b = (y - z) / (sqrt(3) * t)
                # Reconstruct the two original coefficients in (F0,J).
                e = 2 * b + sqrt(3) * r
                f = 2 * r + sqrt(3) * b
                self.assertAlmostEqual(-sqrt(3) * e + 2 * f, r, places=9)
                self.assertAlmostEqual(2 * e - sqrt(3) * f, b, places=9)
                vals.append(a * a + e * e + f * f)
            self.assertAlmostEqual(
                1 / sqrt(max(vals)), 3 * t / sqrt(88 + 48 * t + 7 * t * t)
            )


class Fresh(unittest.TestCase):
    def test_exact_purchases(self):
        from fractions import Fraction
        from math import cos, pi

        import numpy as np

        from composition.fiftynine.gocstep import I, purchase

        records = past(60, "calibrations_localfresh")
        self.assertEqual([x[3] for x in records], [13, 15, 13, 15, 12, 14, 12, 14])
        old = np.array(purchase(I, I), dtype=float)
        for m, sign, t, n, g, e, rows in records:
            x = 2 * cos(pi / m)
            h = float(Fraction(t)) * (sign or 1)
            S = np.array([[-1, x], [0, 1]])
            T = np.array([[1, 0], [x, -1]])
            V = [np.eye(2)]
            for a, b in [(S, T), (T, S)]:
                w = np.eye(2)
                for i in range(m):
                    w = w @ (b if i % 2 else a)
                    V.append(w)
            B = np.array([[(r + x * s) / d for r, s, d in z] for z in rows])
            for w in B:
                self.assertEqual(np.linalg.matrix_rank(w.reshape(4, 4), tol=1e-8), 1)
            A = np.vstack([old, B])
            self.assertEqual(np.linalg.matrix_rank(A), n)
            for s in [1, -1] if not sign else [1]:
                G = np.array([[2 + s * h, -x], [-x, 2 - s * h]])
                Y = np.array([[0, -1], [1, 0]]) @ G
                R = []
                for b in [np.eye(2)] + [v @ Y @ np.linalg.inv(v) for v in V]:
                    for i, j in product(range(2), repeat=2):
                        H = np.zeros((4, 4))
                        H[2 * i : 2 * i + 2, j::2] = b
                        R.append(H.ravel())
                R = np.array(R)
                C = np.linalg.lstsq(A.T, R.T, rcond=None)[0].T
                self.assertLessEqual(np.max(np.sum(abs(C), axis=1)), g + 1e-10)
                self.assertLessEqual(
                    np.max(np.sum((R - C @ A) ** 2, axis=1)), e * 1e-12 + 1e-14
                )
                self.assertLessEqual(e, 10**6)


class Renewal(unittest.TestCase):
    def test_calendar_and_exponents(self):
        D = past(60, "calibrations_localrenew")
        self.assertEqual(D["counts"][2], [[0, 64], [1, 76], [2, 4]])
        self.assertEqual(sum(m for _, _, m in D["profiles"]), 14 * 14 * 13)
        for (_, rows), C in zip(
            D["clock"], past(60, "calibrationsclock")["panels"], strict=True
        ):
            self.assertEqual(
                [x[2] for x in rows],
                [[False, False]] * 3 + [[False, True], [True, True]],
            )
            for i, (l, h, _, *fees) in enumerate(rows):
                v = C["duration"][i]
                a = C["duration"][0]
                self.assertLessEqual(Q(l), 1 - Q(v[1], a[1]))
                self.assertGreaterEqual(Q(h), 1 - Q(v[2], a[2]))
                for p, G in zip(map(Q, (l, h)), fees, strict=True):
                    self.assertEqual(
                        list(map(Q, G)),
                        [1 - 3 * p / 4, Q(1, 2), 1 - p / 4 - p * p / 2, 1 - p / 2],
                    )

    def test_actual_hidden_draws(self):
        D = past(60, "calibrations_localrenew")
        X, Y, Z, V = D["readings"]
        self.assertEqual(Z, [(q - 4) % 13 for q in Y])
        self.assertEqual(V, [(q + 4) % 13 for q in Y])

        def success(readings, p):
            a = p.numerator
            b = p.denominator
            answers = {}
            for chars in product(range(1, 13), repeat=len(readings)):
                w = prod(a + 12 * (b - a) * (u == v) for u, v in pairwise(chars))
                for i in range(4):
                    obs = tuple(
                        h * r[i] % 13 for h, r in zip(chars, readings, strict=True)
                    )
                    answers.setdefault(obs, [0] * 4)[i] += w
            return Q(
                sum(max(v) for v in answers.values()),
                4 * 12 * (12 * b) ** (len(readings) - 1),
            )

        for p in (Q(0), Q(1, 2), Q(2, 3), Q(1)):
            self.assertEqual(success([X, Y], p), 1 - 3 * p / 4)
            self.assertEqual(success([Z], p), Q(1, 2))
            self.assertEqual(success([X, Y, X], p), 1 - p / 4 - p * p / 2)
            self.assertEqual(success([X, Z], p), 1 - p / 2)
            self.assertEqual(success([Z, X], p), 1 - p / 2)
            self.assertEqual(success([X, V], p), 1 - 3 * p / 4)
