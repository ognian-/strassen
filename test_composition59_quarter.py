"""Independent substitutions for the two effects of a finite Pascal measurement."""

import json
import math
from collections import Counter
from itertools import product
from unittest import TestCase

import numpy as np

from composition.campaign59 import ARCHIVE
from composition.fiftynine import multiply as mt
from composition.lvi_pilot.transport import E, add, mul, scale


def data(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


def jet(word, clock, index, angle):
    b, s = divmod(index, 12)
    alpha = 1.0
    beta = 0.0
    k = 8 + 4 * math.pi**2
    c = k * (1 + math.pi / 2) - math.pi**3 / 12
    for z in range(s, s + 12):
        v = {"E": 1, "N": 1j, "D": -1 - 1j}[word[z % 12]]
        m = clock[(b + z) % len(clock)]
        gain = 2 ** ((m ** (angle * 1j) * v).real)
        beta = beta * gain + (c - k * gain) * alpha**3
        alpha *= gain
    return math.log2(alpha), beta / alpha


def strip(h, clock):
    r = sum(1j**j / (3 * math.comb(j + 3, 3)) for j in range(h + 1))
    g = (3 + 2 * r.imag) / (1 - r.real)
    return [
        [jet(w, clock, i, g) for i in range(len(clock) * 12)]
        for w in ("EENDENENDDND", "EENDNDENDDEN")
    ]


class TestPhase(TestCase):
    def test_all_origins(self):
        for k, clock in (("ordinary", (1, 4, 2)), ("shortcut", (1, 2))):
            d = data("detune")[k]
            self.assertEqual(d["periodic_from"], 42)
            self.assertEqual([x[0] for x in d["early"]], list(range(42)))
            for h in (0, 1, 2, 7, 13, 41):
                a, b = strip(h, clock)
                for i, j in product(range(len(a)), repeat=2):
                    self.assertEqual(i // 12 == j // 12, abs(a[i][0] - b[j][0]) < 1e-8)
                    if i // 12 == j // 12:
                        self.assertGreater(abs(a[i][1] - b[j][1]), 1e-6)
                for ix, (i, j, l, r) in enumerate(d["early"][h][2]):
                    at = int(ix != 0)
                    self.assertAlmostEqual(
                        abs(a[i][at] - b[j][at]), l / 1e9, delta=2e-6
                    )
                    self.assertLessEqual(r - l, 2)

    def test_first_variation(self):
        info = data("detune")["ordinary"]["critical"]
        self.assertEqual(len(info["rows"]), 46)
        self.assertEqual(info["unknown"][0], [26, 34])
        self.assertEqual(info["known"][0], [30, 28])
        for i, j, a, b in info["rows"]:
            for word, k, r in (("EENDENENDDND", i, a), ("EENDNDENDDEN", j, b)):

                def g(h, w=word, k=k):
                    return jet(w, (1, 4, 2), k, (math.pi + h) / math.log(2))

                x, y = g(1e-6), g(-1e-6)
                self.assertAlmostEqual((x[0] - y[0]) * 5e5, -2, places=6)
                self.assertAlmostEqual((x[1] - y[1]) * 5e5, r[0] / 1e6, delta=1e-3)


class TestLaws(TestCase):
    def test_table(self):
        for i, j in product(range(1, 8), repeat=2):
            a, b = mt.LEFT[i], mt.LEFT[j]
            self.assertTrue(np.array_equal(a @ b + b @ a, -2 * (i == j) * mt.E))
        for s, h, ls, k, mark in data("multiply")["spin"]:
            W = mt.spun(s, h)
            n = sum(v * v for v in s)
            for i, j in ((1, 2), (4, 7), (2, 2), (3, 1)):
                y = mul(E[i], mul(E[j], tuple(s)))
                rhs = mul(
                    tuple(W[i, j, :1]) + tuple(h * int(z) for z in W[i, j, 1:]),
                    tuple(s),
                )
                self.assertEqual(scale(n, y), rhs)
        A, B, C = E[1:4]
        self.assertEqual(mul(mul(A, B), C), mul(A, mul(B, C)))

    def test_hidden(self):
        # Four independently transported coordinates. Neither order nor handedness is sent.
        for axes in [(0, 1, 2, 4, 3, 7, 6, 5), (0, 7, 2, 6, 3, 1, 4, 5)]:
            W = mt.M[np.ix_(axes, axes, axes)]
            self.assertEqual(sum(mt.fixed(W)), 1)
            mt.adaptive(W, 7)
        w = data("multiply")["signed"]
        self.assertEqual([z[0] for z in w["prefix"]], [10, 60, 184])
        self.assertEqual([z[0] for z in w["omit"]], [464, 480, 480, 184])

    def test_compensated_residual(self):
        u, v, w = [
            tuple((i + p) % 5 - 2 if i else 0 for i in range(8)) for p in (1, 3, 4)
        ]
        a, b = mul(mul(u, v), w), mul(u, mul(v, w))
        self.assertEqual(
            tuple(mt.mate(np.array(u), np.array(v), np.array(w), np.array(a))), b
        )
        self.assertTrue(any(add(a, scale(-1, b))))


class TestMenus(TestCase):
    def test_finite(self):
        # Compute cross answers without packing them in a single integer.
        T = mt.signed()
        for z in data("mixed"):
            for k, (price, records) in z["first"].items():
                for gap, i, j, w in records:
                    self.assertEqual(sum(v * v for p in w for v in p), price)
                    self.assertEqual(int(k), len(w))
                    x = np.zeros((7, z["t"] * 2), np.int64)
                    x[: len(w)] = w
                    y = [
                        np.einsum("i,j,nijk->nk", x[:, m], x[:, m + 1], T)
                        for m in range(0, x.shape[1], 2)
                    ]
                    counts = Counter(map(tuple, np.concatenate(y, axis=1)))
                    self.assertEqual(len(counts), 480)
        prices = data("mixed")[0]["first"]
        self.assertEqual(min(p[0] for p in prices.values()), 14)
        self.assertEqual(prices["4"][0], 25)

    def test_damage(self):
        for rec in data("recoverlaw"):
            n, e = rec["lies"], rec["erased"]
            record = rec["record"]
            self.assertEqual(len(record), 3 + 2 * n + e)
            self.assertEqual(sum(r[3] is None for r in record), e)
            for k in (0, 1):
                err = [int(r[1 + k] != r[3]) for r in record if r[3] is not None]
                self.assertEqual(sum(err[:-1]), n)
                self.assertEqual(sum(err), n + k)
            for q, a, b, out, z in record:
                u, v = ((0, *row) for row in q)
                x = mul(u, v)
                self.assertEqual(list(x[1:]), a)

                # The second spinor is L_3 of the first. Its table is the
                # corresponding line reflection of both inputs and the output.
                def j(t):
                    return tuple(y if i in (0, 3) else -y for i, y in enumerate(t))

                self.assertEqual(list(j(mul(j(u), j(v)))[1:]), b)
