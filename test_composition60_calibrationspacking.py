"""Independent exact short-stream enumeration with no geometric-series formula."""

import unittest
from itertools import groupby, product

from composition.sixty.calibrationsreset import Price, past


def totals(bits, K, split, kind, D):
    i = end = fees = 0
    n = len(bits)
    header = n.bit_length() + 3 + K[0] + 1 + split * (K[1] + 1)
    while i < n:
        if kind == "observe":
            if i >= end:
                end = min(n, i + 2 * D - 1)
                L = min(end - i, D)
                if i + D < end and bits[i + D - 2] != bits[i + D - 1]:
                    L -= 1
            else:
                L = end - i
        else:
            L = min(n - i, D)
        fees += header
        legs = [(s, len(list(q))) for s, q in groupby(bits[i : i + L])]
        if i and kind == "carry":
            fees -= 1
            last = bits[i - 1]
            first = legs.pop(0)[1] if last == legs[0][0] else 0
            k = K[last]
            fees += k + 1 + (first >> k)
        for s, m in legs:
            k = K[s]
            fees += k + 1 + ((m - 1) >> k)
        i += L
    return fees


class Reset(unittest.TestCase):
    def test_exact(self):
        for e in [0, 2]:
            P = Price(3, 5, e)
            W = []
            for bits in product(range(2), repeat=P.n):
                x = P.x[bits[0]]
                for i in range(1, P.n):
                    x *= (
                        P.T - P.n + P.x[bits[i]]
                        if bits[i] == bits[i - 1]
                        else P.x[bits[i]]
                    )
                W.append((bits, x))
            den = P.n * P.T ** (P.n - 1)
            self.assertEqual(sum(m for _, m in W), den)
            for K, kind, D in product(
                [(0, 0), (1, 1), (1, 2)], ["plain", "carry", "observe"], [2, 3, 4, 5]
            ):
                split = K[0] != K[1]
                target = P.D * sum(m * totals(bits, K, split, kind, D) for bits, m in W)
                self.assertLessEqual(P.cost(D, K, split, kind, 0) * den, target)
                self.assertGreaterEqual(P.cost(D, K, split, kind, 1) * den, target)
            for x, k, L in product(P.x, range(4), range(1, 21)):
                r, b = P.rates(x, k)
                self.assertLessEqual(r * L + b, P.leg(L, x, k, 1))

    def test_replays(self):
        rows = past(60, "calibrationsreset")
        self.assertEqual(len(rows), 5)
        for u, v, base, a, geom, j, e, data, training in rows:
            P = Price(u, v, e)
            tar = P.D * (base - a)
            for split, V in enumerate(data):
                if not V:
                    continue
                self.assertEqual(len(V), 9)
                for kind, name, D, count, tail, k, l, drop, twice in V:
                    fee = {"none": 0, "once": 10, "always": 10 * count}[name]

                    def net(s, point, tar=tar, P=P, k=k, l=l, split=split, kind=kind):
                        return (
                            (tar - P.cost(point, (k, l), split, kind, s)) * 10**6 // P.D
                        )

                    self.assertEqual(drop, net(0, D) - 10**6 * fee)
                    self.assertEqual(drop, net(1, D) - 10**6 * fee)
                    self.assertGreaterEqual(drop, 0)
                    self.assertEqual(twice[2], net(1, 2 * D))
                    self.assertEqual(twice[4], twice[2] - 10**7 * twice[0])
            if training is not None:
                self.assertEqual(training[0], min(training[1]))
                self.assertGreater(training[0][0], 0)


class Pilots(unittest.TestCase):
    def test_histories(self):
        from composition.sixty.calibrationspilots import attempts, interval

        d, w = attempts(2, 3, 2, 4)
        self.assertEqual(d, 100)
        p = [16, 36, 48]
        q = [34, 54, 12]

        def optimal(t, x, y, oracle):
            stop = max(0, 40 * y - 35 * x)
            if t == 4:
                return y * 40 if oracle else stop
            return max(
                stop,
                sum(
                    optimal(t + 1, x * a // 100, y * b // 100, oracle)
                    for a, b in zip(p, q, strict=True)
                )
                - 2 * (x + y),
            )

        low, high = interval(w, 35, 40, 1)
        for further, v in enumerate((low, high)):
            m = (optimal(0, d**4, d**4, further) - 2 * d**4) * 10**6
            self.assertLessEqual(abs(m - v * (2 * d**4)), 2 * d**4 - 1)

    def test_activation(self):
        data = past(60, "calibrationspilots")
        self.assertEqual(len(data), 4)
        S = [r for _, _, g, _ in data for r in g]
        self.assertEqual(len(S), 72)
        self.assertLess(max(v[-1] for v in S), 0)
        self.assertEqual(sum(r[-2] > -(10**6) for r in S), 1)
        for k, m, expected in [("carry", 1879, 1884), ("observe", 2235, 2242)]:
            W = [q for q in data[0][3] if q[0] == k]
            self.assertEqual([r[1] for r in W], list(range(m, expected + 1)))
            self.assertGreater(W[-1][-2], 0)
            self.assertLess(max(r[-1] for r in W[:-1]), 0)
