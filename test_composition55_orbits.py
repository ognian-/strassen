"""Independent finite inverse transfers, calendars and clocks for LV."""

import itertools
import json
import math
import unittest
from functools import cache

import numpy as np

from composition.campaign55 import ARCHIVE
from composition.fiftyfive import phasepair as P
from composition.fiftyfive.pressure import FIRST, SECOND, guarded, steps

N = 6


def poch(z, d):
    return math.prod(z + i for i in range(d)) / math.factorial(d)


def interpolate(u, r):
    return math.prod((u - i) / (r - i) for i in range(N + 1) if r != i)


@cache
def table(w):
    # Backwards finite-time Haar integral on radial test exponents
    # u=0,...,6. Interpolate each remaining polynomial at the needed
    # half-integer input. Use neither the cyclic solve nor its moments.
    W = np.clongdouble(w)
    data = []
    for d in range(N + 1):
        mtx = np.zeros((N + 1, N + 1, N + 1, N + 1), dtype=np.clongdouble)
        for i in range(N + 1):
            m = 2 * i - N
            for p in range(d + 1):
                q = d - p
                g = m // 2 + p - q
                if g % 2 or abs(g) > N:
                    continue
                for u in range(N + 1):
                    coeff = (
                        poch(np.longdouble(2 + u + m) / 4, p)
                        * poch(np.longdouble(2 + u - m) / 4, q)
                        * W**p
                        * W.conjugate() ** q
                    )
                    for r in range(N + 1):
                        mtx[i, u, (N + g) // 2, r] += coeff * interpolate(
                            np.longdouble(u) / 2 + d, r
                        )
        data.append(mtx.reshape((49, 49)))
    return data


def finite(w):
    result = np.zeros((49, 7), dtype=np.clongdouble)
    result[21:28, 0] = 1
    old = None
    for _ in range(5):
        for c in reversed(w):
            nxt = np.zeros_like(result)
            for d, M in enumerate(table(c)):
                nxt[:, d:] += M @ result[:, : 7 - d]
            result = nxt
        f = result[21].real
        cur = [0]
        for k in range(1, 7):
            cur.append(f[k] - sum(i * cur[i] * f[k - i] for i in range(1, k)) / k)
        if old is not None:
            diff = np.array(cur) - old
        old = np.array(cur)
    return diff


class Orbits(unittest.TestCase):
    def test_inverse(self):
        panel = json.loads((ARCHIVE / "pressure.json").read_text())
        from fractions import Fraction

        for i in (0, 4):
            row = panel["controls"][i]
            x, y = row["words"]
            a, b = (finite(tuple(steps(z))) for z in (x, y))
            expected = [float(Fraction(s)) for s in row["log_difference_fixed"]]
            np.testing.assert_allclose((a - b)[4:], expected, rtol=1.0e-7, atol=2.0e-5)

    def test_guarded(self):
        for w in ("AB", "BA"):
            c = steps(w)
            out = []
            for x in itertools.product((0, 1), repeat=len(c)):
                if any(a * b for a, b in zip(x, x[1:] + x[:1])):
                    continue
                letters = "".join(("0110111", "0111011")[i] for i in x)
                score = sum(
                    round(abs(c[i % len(c)]) ** 2)
                    for i, t in enumerate(letters)
                    if t == "0"
                )
                out.append(score - 2 * sum(round(abs(t) ** 2) for t in c))
            self.assertCountEqual(out, list(guarded(c).elements()))

    def test_power(self):
        for r in (0, 1, 3, 7):
            x, y = P.pair(r)
            self.assertNotIn(x, y + y)
            self.assertEqual(P.power(x), P.power(y))
            for w in (x, y):
                a = [
                    sum(P.DIGIT[c] * 2**j for j, c in enumerate(v)) for v in P.starts(w)
                ]
                self.assertEqual(tuple(a), P.jets(w))
            for h in range(1, len(x) // 4):
                self.assertEqual(P.windows(x, h), P.windows(y, h))

    def test_holonomy(self):
        def power(a):
            return np.abs(np.fft.fft(a)) ** 2

        for b in (True, False):
            x, y = [steps(w, b) for w in (FIRST, SECOND)]
            np.testing.assert_allclose(power(x), power(y), atol=1e-8)
            np.testing.assert_allclose(
                power(np.abs(x) ** 2), power(np.abs(y) ** 2), atol=1e-8
            )
