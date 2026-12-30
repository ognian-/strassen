"""Log-window inverse contrast specified in gain_design.md.

Estimates the improvement over one at the leading inverse term. The
reported scores are finite, deterministic sums. No tests for unsampled
zeros or for an asymptotic hypothesis are performed.
"""

from math import ceil, cos, exp, log, pi, sqrt

import numpy as np

from .resolution import lam_array
from .zeta_bands import source

WIDTHS = (1, 2, 4, 6, 8)
FIXED = ("zeros8", "zeros32", "midpoints8", "midpoints32", "zero1", "midpoint1")


def frequencies(g):
    g = np.array(g, dtype=float)
    mid = (g[1:] + g[:-1]) / 2
    return {
        "zeros8": g[:8],
        "zeros32": g[:32],
        "midpoints8": mid[:8],
        "midpoints32": mid[:32],
        "zero1": g[:1],
        "midpoint1": mid[:1],
    } | {f"{j}pi/{h}": [g[0] + j * pi / h] for h in WIDTHS for j in (1, 2)}


def grid(freq, weights, chunk=2**16):
    table = {k: np.zeros((2, 2, 64)) for k in freq}
    targets = np.zeros((2, 64))
    for j in range(2, len(weights), chunk):
        end = min(len(weights), j + chunk)
        n = np.arange(j, end, dtype=float)
        t = np.log(n)
        a = np.floor(4 * t).astype(np.int32)
        u = t - a / 4
        inv = -2 / np.sqrt(n)
        r = weights[j:end] - 1

        def deposit(A, v, a=a, u=u):
            A[0] += np.bincount(a, v, minlength=64)
            A[1] += np.bincount(a, v * u, minlength=64)

        deposit(targets, r * r)

        def record(key, v, r=r, deposit=deposit):
            deposit(table[key][0], 2 * v * r)
            deposit(table[key][1], v * v)

        for word in ("zeros", "midpoints"):
            c = np.zeros_like(n)
            for i, g in enumerate(freq[word + "32"], 1):
                c += np.cos(t * g)
                if i == 1:
                    record(word[:-1] + "1", inv * c)
                if i in (8, 32):
                    record(word + str(i), inv * c)
        for k, v in freq.items():
            if k not in FIXED:
                record(k, inv * np.cos(t * v[0]))
    return table, targets


def win(A, h, left):
    k = 4 * h
    d = left + k
    l = A[..., 0, left:d]
    r = A[..., 0, d : d + k]
    c = A[..., 1, left:d] - A[..., 1, d : d + k]
    return np.sum((l * np.arange(k) + r * np.arange(k, 0, -1)) / 4 + c, axis=-1) / (
        h * h
    )


def direct(g, a, x, h):
    s = t = 0.0
    for i in range(max(2, ceil(exp(x))), ceil(exp(x + 2 * h))):
        w = (h - abs(log(i) - x - h)) / (h * h)
        v = -2 * sum(cos(f * log(i)) for f in g) / sqrt(i)
        s += 2 * (a[i] - 1) * v * w
        t += v * v * w
    return s, t


def prediction(k, L, x, h):
    if k in FIXED:
        return (2 if k.startswith("zero") else -2) * len(L)
    j = int(k.split("p")[0])
    sinc = 0 if j == 2 else 2 / pi
    return 4 * sinc**2 * cos(j * pi * (1 + x / h)) - 2


def run():
    freq = frequencies(source())
    N = ceil(exp(16))
    a = lam_array(N)
    rows, base = grid(freq, a)
    out = {}
    checks = 0
    for h in WIDTHS:
        band = []
        for left in range(65 - 8 * h):
            x = left / 4
            values = {}
            for key in (*FIXED, f"1pi/{h}", f"2pi/{h}"):
                c = win(rows[key], h, left)
                s, u = map(float, c)
                z = prediction(key, freq[key], x, h)
                values[key] = [round(v, 10) for v in (s, u, s - u, z)]
                if h <= 4 and left in (0, 2):
                    np.testing.assert_allclose(
                        c, direct(freq[key], a, x, h), rtol=3e-12, atol=2e-11
                    )
                    checks += 1
            band.append(
                {
                    "start": x,
                    "loss_of_one": round(float(win(base, h, left)), 10),
                    "values": values,
                }
            )
        out[h] = band
    return {
        "upper_label": N - 1,
        "columns": ["cross", "cost", "gain", "asymptotic_comparison"],
        "direct_controls": checks,
        "windows": out,
    }
