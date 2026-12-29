"""Cyclic characters, complete rotation multisets and the even outer quotient."""

import unittest
from fractions import Fraction
from itertools import combinations_with_replacement, product

from composition.lvii_pilot.gln import descent as d
from composition.lvii_pilot.gln import fibres as f
from composition.lvii_pilot.gln import parity as p


def add(*x):
    return tuple(map(sum, zip(*x)))


def scale(c, x):
    return tuple(c * t for t in x)


def power(i):
    return tuple((-1) ** ((i % 8) // 4) if j == i % 4 else 0 for j in range(4))


def prod(x, y):
    # A primitive eighth root satisfies X^4+1=0.
    z = [0] * 7
    for i, j in product(range(4), repeat=2):
        z[i + j] += x[i] * y[j]
    return z[0] - z[4], z[1] - z[5], z[2] - z[6], z[3]


def scalar(x):
    assert x[1:] == (0, 0, 0)
    return x[0]


def trace(x, y, b, m):
    def tr(h, j, k):
        terms = []
        for z, r, w in zip(x, y, b):
            for s in [-1, 1]:
                a = power(s * (h * z + j * r + k * w))
                for u in range(m):
                    terms.append(scale(Fraction(17) ** ((m - 1 - 2 * u) * k), a))
        return add(*terms)

    u = tr(1, 0, 0)
    v = tr(0, 1, 0)
    D = scalar(prod(u, tr(1, 2, 0)))
    t = tr(0, 0, 1)
    C = 2 * m * scalar(prod(t, t)) + scalar(
        prod(add(prod(u, tr(1, 0, 1)), scale(2, prod(v, tr(0, 1, 1)))), tr(1, 1, 1))
    )
    A = sum(Fraction(17) ** j for j in range(1 - m, m, 2))

    def sine(r):
        return add(power(r - 2), power(2 - r))

    K = 1
    for j in range(m):
        for z, r in zip(x, y):
            K *= scalar(add(prod(u, sine(z)), scale(2, prod(v, sine(r)))))
    return D // (m * m), C / (m * A * A), K


class ParityTests(unittest.TestCase):
    def test_spectra(self):
        def read(C):
            return min(
                tuple(sorted((s * j + b) % 8 for s in (-1, 1) for j in C))
                for b in (0, 4)
            )

        masks = [
            tuple(read(p.rep(k, 0, f.coords(d.image(g, j, i)))) for g, j in f.AR)
            for k, i in product(range(3), d.LABELS)
        ]
        self.assertEqual(len(set(masks)), 6)
        for k, r, i, h in product(range(3), range(3), range(4), range(4)):
            self.assertEqual(
                masks[4 * k + i] == masks[4 * r + h],
                (k == 0) == (r == 0) and min(i, 2) == min(h, 2),
            )

    def test_weights(self):
        words = list(product(range(4), repeat=2))

        def row(w):
            out = []
            for h, j in words:
                out.append(
                    min(
                        tuple(
                            sorted(
                                (s * (h * x + j * y) + e) % 8
                                for x, y in w
                                for s in [1, -1]
                            )
                        )
                        for e in [0, 4]
                    )
                )
            return out

        target = row(tuple(zip(p.rep(1, 0, p.V), p.rep(1, 0, p.W))))
        matching = []
        for w in combinations_with_replacement(product([1, 3], [1, 3, 5, 7]), 4):
            if row(w) == target:

                def normalize(v):
                    x, y = zip(*v)
                    a = 4 * int(sum(t == 3 for t in x) > 2)
                    b = 4 * int(sum(t in [3, 5] for t in y) > 2)
                    return tuple(
                        sorted(
                            min(
                                ((u + a) % 8, (r + b) % 8), ((-u - a) % 8, (-r - b) % 8)
                            )
                            for u, r in v
                        )
                    )

                matching.append(normalize(w))
        self.assertEqual(len(matching), 8)
        self.assertEqual(set(matching), set(p.weights()["types"]))

    def test_all_lengths(self):
        table = p.measurements()
        for k, e, i, m in product(range(3), range(2), range(4), range(1, 6)):
            x, y, b = [p.rep(k, e, t) for t in [p.V, p.W, p.B[i]]]
            D, C, K = trace(x, y, b, m)
            a, h, j = table[2 * k + e][i]
            self.assertEqual((D, C), (a, h))
            if m % 2:
                self.assertEqual(K, (m**4 * j) ** m)
        self.assertEqual(p.profiles()[4]["joint"], 12)
        self.assertEqual(p.profiles()[3]["joint"], 24)


if __name__ == "__main__":
    unittest.main()
