"""Read the second coefficient using three squared radii and no scale."""

import json
from math import log

import numpy as np

from ..fiftyeight import radial

REQUIRES = ("taps",)
ALPHA = 2.5
LIMITS = {"weight": 125 / 42, "time": 25 / 6, "selected": 65 / 12}


def cdf(x, name, n):
    t = (1 - x) / x
    if name != "weight":
        return radial.law(t, "original5" if name == "time" else "selected3", n)
    # x F(x) - int_0^x F(s) ds. Normalize by the same expression at x=1.
    v, w = radial.nodes(n)
    v = v**2
    w = 2 * v**0.5 * w

    def mean(y):
        z = y[..., None] * v
        return radial.law((1 - z) / z, "original3", n) @ w

    return x * (radial.law(t, "original3", n) - mean(x)) / (1 - mean(np.array(1.0)))


def probabilities(h, b, name, n):
    # J(y) = 1 + b int_y^1 F(s)/s^b ds/s. Use s = exp(-t).
    z, w = radial.nodes(n)
    out = []
    for y in [h, 2 * h, 4 * h]:
        l = -log(y)
        t = l * z**2
        x = np.exp(-t)
        p = y**b * (1 + b * l * ((cdf(x, name, n) / x**b) @ (2 * z * w)))
        out.append(float(p))
    return out


def recover(h, b, p):
    def ratio(u):
        return log(2) if u == 0 else (2**u - 1) / u

    c0, c1 = (ratio(ALPHA - b + i) for i in [0, 1])
    d, e = [(p[j] - p[j + 1] / 2**b) / (2**j * h) ** ALPHA for j in [0, 1]]
    return (d - e) * c0 / (h * c1 * (2 * d - e))


def run(times, inputs):
    result = []
    for b in (2, 2.5, 3):
        for name in LIMITS:
            for k in (8, 12, 16):
                h = 2.0 ** (-k)
                p = probabilities(h, b, name, 96)
                r = recover(h, b, p)
                q = recover(h, b, probabilities(h, b, name, 64))
                assert 0 < p[0] < p[1] < p[2] < 1 and abs(q - r) < 0.001
                best = min(LIMITS, key=lambda s: abs(r - LIMITS[s]))
                result.append([int(2 * b), name, k, p, r, q, best])
    corrections = json.loads((inputs / "taps.json").read_text())["corrections"]
    moments = {}
    for name in LIMITS:
        (a, p), (b, q) = [
            (3.5 / (j + 3.5), 1 - 3.5 / (j + 3.5) * v)
            for s, j, _, v in corrections
            if s == name and j >= 4096
        ]
        moments[name] = (1 - p / q) / (a - b)
    return {"bands": result, "moments": moments}
