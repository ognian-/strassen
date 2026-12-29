"""Independent orbit and movement checks for the higher compass tests."""

from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from composition.fiftyseven import doublepower as p
from composition.fiftyseven.fifthprice import interlace
from composition.fiftyseven.fourmarks import dwell, evidence, pattern, price
from composition.fiftyseven.mixtures import derivative, scaled
from composition.fiftyseven.tenth import triple
from composition.fiftysix import compasspairs as c


def pairread(w, i, h):
    return w[i] * w[(i + 1) % len(w)] * w[(i + h) % len(w)] * w[(i + h + 1) % len(w)]


class TestHigher(TestCase):
    def test_population(self):
        for n in range(4, 13, 2):
            V = {p.canonical(w, n) for w in range(1 << n) if w.bit_count() * 2 == n}
            self.assertEqual(sorted(V), sorted(p.necklaces(n)))
            for w in V:
                v = p.inverse(w, n)
                self.assertEqual(c.power(p.text(w, n)), c.power(p.text(v, n)))
            f = p.first(n)
            self.assertIsNone(f[1])
            if n == 10:
                self.assertEqual(f[0], (55, 59))

    def test_linear(self):
        for n in (10, 16, 24):
            u, v = c.least(16)
            d = p.delta(c.power(c.alt(u)), c.power(c.alt(v)))
            q, z = p.weights(16)
            self.assertEqual(
                c.formula(d), Q(sum(a * b for a, b in zip(d[1:9], z, strict=True)), q)
            )
            w = [0] + [int(i >= 2) * (i % 3 - 1) for i in range(1, n // 2 + 1)]
            y = p.extend(w[1:])
            self.assertEqual(scaled(y, 1), c.formula(y))
            # Differentiate at one by independent centred differences.
            h = Q(1, 10**9)
            x = (scaled(y, 1 + h) - scaled(y, 1 - h)) / (2 * h)
            self.assertLess(abs(derivative(y) - x), Q(1, 10**12))

    def test_alternating_interlace(self):
        a, b = c.least(16)
        u, v = interlace(a, b)
        self.assertEqual(c.power(u), c.power(v))
        self.assertEqual(c.power(c.alt(u)), c.power(c.alt(v)))
        self.assertEqual(triple(u) ** 2 - triple(v) ** 2, 64)
        for t in (a, b, u, v):
            for h in (2, 3, 6):
                self.assertEqual(
                    c.power(c.alt(t))[h], sum(pairread(t, i, h) for i in range(len(t)))
                )

    def test_arc(self):
        # Exhaust the walks themselves to the first successful price.
        signs = [
            tuple(1 - 2 * v for v in x)
            for x in ((1, 1, 1, 0, 0, 0), (1, 0, 1, 0, 0, 1))
        ]
        n, h = 6, 2
        T = (0, 1, h, h + 1)
        X, Y = [pattern(s, T) for s in signs]
        for hidden in (True, False):
            D = evidence(n, X, Y, T, hidden)
            for loss in (True, False):

                def enough(visited, loss=loss, hidden=hidden):
                    for lost in visited if loss else [None]:
                        labels = {
                            j
                            for j in range(n)
                            if {(j + t) % n for t in T} <= visited - {lost}
                        }
                        choices = [
                            {
                                tuple(pairread(w, (i + k) % n, h) for i in labels)
                                for k in range(n if hidden else 1)
                            }
                            for w in signs
                        ]
                        if choices[0] & choices[1]:
                            return False
                    return True

                A = B = None
                for t in range(n + 1):
                    for w in product((1, -1), repeat=t):
                        q = 0
                        visited = {q}
                        for e in w:
                            q = (q + e) % n
                            visited.add(q)
                        if enough(visited):
                            if A is None:
                                A = t
                            if not q and B is None:
                                B = t
                R = price(n, T, D, loss)
                self.assertEqual((A, B), (R[0][0], R[1][1]) if R else (None, None))

    def test_every_lag(self):
        a, b = c.least(16)
        for d in (1, 2, 3, 4, 8):
            f, g = (c.power(c.alt(dwell(z, d))) for z in (a, b))
            self.assertEqual(
                [i for i in range(len(f)) if f[i] != g[i]],
                [h * d for h in (3, 6, 10, 13)],
            )
