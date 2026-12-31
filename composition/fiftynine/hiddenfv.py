"""Test both undisclosed refinements at once on all active slopes."""

import json
from fractions import Fraction as F

from mpmath.ctx_iv import MPIntervalContext

from .support import cover

REQUIRES = ("support", "alarms")


def curvature(iv, s):
    w = 1 - s
    n = 2**s
    a0 = (1 + n) ** (1 / s)
    b0 = 2 ** (1 / s)
    g = a0 + b0 + 1
    t = 2 ** (-1 / w)
    r = (t * g / ((1 - t) * b0)) ** s
    assert 0 < r < 1
    den = g**s * (1 - t) ** w + 1
    a = ((1 - t) * a0 / g) ** w / den
    b = ((1 - t) * b0 / g) ** w / den
    v = 1 / (2 * den)
    x = v * (1 - r)
    q = a * (n - 1) / 2
    z = iv.mpf(1) / 2
    assert 0 < x and v < z  # x < v follows from r > 0
    # y adjusts to retain the terminal budget when a or v changes.
    # Take derivatives in bits. Multiply the Hessian by (1-s) ln 2.
    alpha = iv.ln(b / a) / iv.ln(2)
    beta = iv.ln(b / v) / iv.ln(2)
    diag_a = -w * q / (a * (a + q)) - s * (1 / a + 1 / b)
    diag_v = -1 / v - s / b
    c = 1 / (2 * x) - w / (z - x)
    d = w / (v * r)
    aa = diag_a + (c + d) * alpha**2
    av = alpha * (c * beta + d * (beta - 1))
    vv = diag_v + c * beta**2 + d * (beta - 1) ** 2
    return aa, vv, aa * vv - av**2


def run(times, inputs):
    S = json.loads((inputs / "support.json").read_text())
    alarms = json.loads((inputs / "alarms.json").read_text())
    assert F(S[0]["dual"][0]) == F(109, 125) < F(9, 10)
    assert F(S[1]["dual"][0]) == F(22, 35) > F(39, 64)
    assert F(alarms["inside"][0]) == F(39, 64)
    end = cover(F(24506, 10000), F(7), ((F(9, 10), F(1)),))
    iv = MPIntervalContext()
    iv.dps = 35
    cuts = []

    def visit(a, b):
        aa, vv, det = curvature(iv, iv.mpf([a, b]) / 100000)
        if aa < -6 and vv < -6 and det > 50:
            cuts.append([a, b])
        else:
            assert b - a >= 2, (a, b, aa, vv, det)
            k = (a + b) // 2
            visit(a, k)
            visit(k, b)

    for i in range(60000, 90000, 500):
        visit(i, i + 500)
    return {
        "high": end,
        "denominator": 100000,
        "cells": cuts,
        "diagonal_upper": -6,
        "determinant_lower": 50,
    }
