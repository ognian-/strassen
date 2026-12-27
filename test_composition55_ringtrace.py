"""Recompute complete weights by enumerating address words in lexical order."""

import json
from fractions import Fraction as Q
from itertools import product
from math import cos, exp, log, pi, sin
from pathlib import Path
from unittest import TestCase


def data():
    archive = Path(__file__).parent / "artifacts"
    return json.loads((archive / "campaign55/ringtrace.json").read_text())


def good(w, C):
    q = Q(1)
    for i in reversed(w):
        q = (2 * q + i) / (1 + 2 * i)
        if q > C:
            return False
    return True


def inversetrace(w, sign):
    target = 5
    scale = 1
    for bit in reversed(w):
        a, b = 4.25 + bit, 4.75 + bit
        for _ in range(55):
            x = (a + b) / 2
            s, c = sin(pi * x), cos(pi * x)
            value = x + 0.25 - (x / 2 + 0.25) * c + sign * s**8 * c / 2
            if (value < target) ^ bit:
                a = x
            else:
                b = x
        target = x
        scale /= abs(
            1
            - c / 2
            + pi * (x / 2 + 0.25) * s
            + sign * pi / 2 * (8 * s**7 * c * c - s**9)
        )
    return scale


class Rings(TestCase):
    def test_complete(self):
        for k, C, arcs, h in data()["arcs"]:
            if k <= 12:
                ws = [w for w in product((0, 1), repeat=k) if good(w, C)]
                self.assertEqual(len(ws), arcs[0][1][0])
                self.assertEqual(
                    arcs[1][2][0], sum(6 ** sum(w) * 5 ** w.count(0) for w in ws)
                )
            d = float(Q(h["mean"]))
            x = exp(-d * log(7 / 6)) * 10**9
            self.assertLess(h["cube"][0], x)
            self.assertLess(x, h["cube"][1])
            for _, v, t in arcs:
                for z in (v, t):
                    for y in z[1:3]:
                        self.assertLessEqual(z[3], y)
                        self.assertLessEqual(y, z[4])
                        self.assertLessEqual(abs(2**k * y - 2**k // 3 * z[0]), z[5])

    def test_analytic(self):
        for s, rows, _ in data()["jet7"]:
            for C, a, b in rows:
                trace = sum(
                    inversetrace(w, s) for w in product((0, 1), repeat=8) if good(w, C)
                )
                self.assertLess(a, 10**24 * trace)
                self.assertLess(10**24 * trace, b)
