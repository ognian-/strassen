"""Small independent checks of decoder branches and the signed physical data."""

from itertools import combinations
from math import comb, gcd
from unittest import TestCase

from gmpy2 import invert, mpz

from composition.fiftyeight.calibrations_joint import past
from composition.fiftynine._binprices import Instrument
from composition.sixty.planar_angles import optimum
from composition.sixty.planar_bits import schedule, table
from composition.sixty.planar_flats import distribution
from composition.sixty.planar_receiver import nearest


def rank(cols, q):
    pivots = {}
    for c in cols:
        v = [x % q for x in c]
        while any(v):
            t = next(i for i, x in enumerate(v) if x)
            if t not in pivots:
                inv = pow(v[t], -1, q)
                pivots[t] = [x * inv % q for x in v]
                break
            v = [(x - v[t] * y) % q for x, y in zip(v, pivots[t], strict=True)]
    return len(pivots)


class Planar(TestCase):
    def test_intersections(self):
        points = [
            (0, 0, 0, 0),
            (1, 0, 0, 0),
            (0, 1, 0, 0),
            (0, 0, 1, 0),
            (0, 0, 0, 1),
            (0, 0, 0, 1),
            (2, 0, 0, 0),
            (3, 0, 0, -1),
            (-1, 2, 3, 1),
            (1, 2, 3, 1),
        ]
        for data in distribution(list(zip(*points, strict=True)), 4, len(points)):
            k = data["drops"]
            rows = [[0] * (k + 1) for _ in range(k + 1)]
            for c in combinations(points, k):
                rows[rank(c, 2)][rank(c, 3)] += 1
            self.assertEqual(rows, data["ranks"])

    def test_signed_circuit(self):
        K = [mpz(x) for x in [9, -7, -9, 0, 2]]
        c = [34, 0, -12]
        rows = [
            [mpz(y) * v // K[0] + (a if a < 3 else a - 4) for a, v in enumerate(K)]
            for y in c
        ]
        r = schedule(3, 1, 1, 1, 3, 34)
        C, start, masks, residual = table(rows, K, r)
        self.assertEqual(c, C)
        x = [5, -2, 7, -4, 8]

        def linear(a):
            return sum(u * v for u, v in zip(a, x, strict=True))

        def update(L):
            v = linear(start)
            z = 0
            for i, b in enumerate(masks):
                v = 2 * v + linear(b)
                if (abs(L) >> i) & 1:
                    z += v
            return z if L >= 0 else -z

        self.assertEqual(
            list(map(linear, rows)),
            [linear(t) + update(a) for a, t in zip(C, residual, strict=True)],
        )

    def test_all_132_pairs(self):
        B = Instrument(6)
        for units in [False, True]:
            opt = nearest(B.G, B.H, B.d, B.index, units)
            exponents = []
            for i, j in combinations(range(134), 2):
                g, h = B.index[i], B.index[j]
                if not units or max(g, h) == 1:
                    top = abs(B.G[i] * B.H[j] - B.G[j] * B.H[i])
                    e, r = divmod(top, B.d * gcd(g, h))
                    self.assertFalse(r)
                    self.assertTrue(e)
                    exponents.append((int(e), i, j))
            m, i, j = min(exponents)
            self.assertEqual(opt["min"], [i, j, m])
            self.assertEqual([i, j], [16, 37])
            self.assertEqual(m.bit_length(), 136)

    def test_cotangent(self):
        B = Instrument(6)
        result = optimum(B.G, B.H)
        self.assertFalse(result["square"])
        self.assertEqual(result["gain_square_32"], 13845731595)
        self.assertEqual(result["best"]["active"], [[[0, 43], -1], [[69, 111], 1]])
        # Independent check at unit gain by a complete pair comparison.
        x = []
        for i, j in combinations(range(B.n + 2), 2):
            a = B.G[i] * B.G[j] + B.H[i] * B.H[j]
            b = B.G[i] * B.H[j] - B.H[i] * B.G[j]
            x.append((int((abs(a) << 32) // abs(b)), [i, j]))
        self.assertEqual(max(x), (result["base"]["cot32"], [0, 43]))

    def test_minimal_scaled_numerator(self):
        # Independent fundamental domain via the two-row congruence, using
        # the historical installation and coordinates of one omitted address.
        B = Instrument(6)
        g = max(B.index)
        i = B.index.index(g)
        self.assertEqual((g, i), (38, 65))
        a = invert(B.G[B.z], B.d) * B.H[B.z] % B.d
        W = [(h - a * u) // B.d for u, h in zip(B.G, B.H, strict=True)]
        # Evaluate both adjacent multiples around the zero of the largest
        # coordinate. Compare entire vectors separately by maximum and sum.
        x = B.G[i] // g
        y = W[i] // g
        z = invert(y, abs(x))
        V = [((1 - z * y) // x) * u + z * v for u, v in zip(B.G, W, strict=True)]
        self.assertEqual(V[i], g)
        K = [x * v - y * u for u, v in zip(B.G, W, strict=True)]
        self.assertEqual(gcd(*K), 1)
        j = max(range(len(K)), key=lambda i: abs(K[i]))
        totals = []
        for t in range(B.n):
            Y = B.row(t)
            q = [g * u - Y[i] * v for u, v in zip(Y, V, strict=True)]
            k = -q[j] // K[j]
            options = []
            for b in [k, k + 1]:
                C = [abs(u + b * v) for u, v in zip(q, K, strict=True)]
                options.append((max(C), sum(C)))
            # The best choices coincide, proving the peak by the
            # extremal-coordinate lower bound if the tails are larger.
            best = min(options)
            for b in [k - 1, k + 2]:
                self.assertGreater(abs(q[j] + b * K[j]), best[0])
            self.assertEqual(best[1], min(a[1] for a in options))
            totals.append(best)
        self.assertEqual(
            max(t[0] for t in totals), 31504684643998595497520208391752780870062084
        )
        self.assertEqual(
            sum(t[1] for t in totals), 40558337826803375850399363111837205954337902024
        )

    def test_movement(self):
        old = past(60, "movement_advice")
        actual = past(60, "planar_move")
        labels = actual["disclosure"]
        self.assertEqual(len(labels), 6)
        for d, trips in zip(old["orders"], actual["orders"], strict=True):
            X = {
                i: tuple(c[1::2])
                for i, c in zip(
                    old["U"], zip(*d["prefix_values"], strict=True), strict=True
                )
            }

            def price(i, j, X=X):
                a, b = X[i]
                c, d = X[j]
                return abs(a * d - b * c) // 2

            def height(g):
                return [price(i, j) for i, j in combinations(g, 2)]

            self.assertEqual(sum(u == 0 for u in height(old["U"])), 21)
            for label in labels:
                self.assertNotIn(0, height(label))
            second = [[0, 21, 8, 11], [4, 16], [14, 23], [18, 3], [24, 12], [26, 13]]
            for score, parts in [(4, labels), (3, second)]:
                self.assertEqual(sorted(x for g in parts for x in g), old["U"])
                self.assertEqual(
                    [price(g[i], g[i + 1]) for g in parts for i in range(0, len(g), 2)],
                    [1] * 4 + [2] * 3,
                )
                square = 1 if score == 4 else 3
                residuals = []
                for g in parts:
                    for i, j in combinations(g, 2):
                        a, b = X[i]
                        c, e = X[j]
                        top = (a * c + square * b * e) ** 2
                        bottom = square * (a * e - b * c) ** 2
                        residuals.append(score * bottom - top)
                self.assertEqual(min(residuals), 0)
            outside = [i for i in X if i not in (8, 16, 23, 21)]
            self.assertNotIn(1, height(outside))
            for route in trips:
                self.assertEqual(route["all"], route["outward"])
                self.assertEqual(len(route["route"]), 6)

    def test_archive(self):
        for board in past(60, "planar"):
            n = board["n"]
            a, b = board["merge"]
            self.assertEqual(a["pairs"], comb(n + 2, 2))
            self.assertGreaterEqual(b["bits"], a["bits"])
            self.assertFalse(board["angles"]["square"])
            self.assertEqual({y for x, y in board["angles"]["best"]["active"]}, {-1, 1})
            self.assertNotEqual(a["min"][:2], board["angles"]["base"]["active"][0][0])
            self.assertEqual(sum(m for _, m in board["bills"]["all"]), b["count"])
            self.assertEqual(a["bits"], {132: 136, 429: 759, 1430: 3245}[n])
            for p in board["flats"]:
                for s in p["profiles"]:
                    self.assertEqual(sum(map(sum, s["ranks"])), comb(n, s["drops"]))
                    if s["drops"] > 1:
                        self.assertGreater(s["eligible"][0], s["eligible"][2])
                    else:
                        self.assertGreaterEqual(s["eligible"][0], s["eligible"][2])
            for bill, _ in board["bills"]["all"]:
                self.assertLess(bill["bits"], bill["dense_bits"])
                self.assertLess(bill["additions"], bill["dense_additions"])
