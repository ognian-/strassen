"""Blind readback of a sampling cost. No proposal counts in this file."""

from math import log, sqrt

import numpy as np

from ..fiftyeight import radial

N = 2**19
HALF = N // 2
B = 2.5
SEED = 590603


def sample():
    rng = np.random.default_rng(SEED)
    parts = []
    for _ in range(N // 512):
        v = np.exp(-np.cumsum(rng.exponential(size=(512, 96)), axis=1) / 1.5)
        w = np.empty_like(v)
        w[:, 0] = 1 - v[:, 0]
        w[:, 1:] = v[:, :-1] - v[:, 1:]
        y = rng.exponential(size=v.shape)
        parts.append(rng.gamma(1.5, size=512) * np.sum(0.75 * w / (y * y), axis=1))
    X = np.concatenate(parts)
    E = rng.exponential(size=N)
    H = rng.exponential(size=N)
    U = rng.random(size=N)
    return X, E, H, U, rng


def blind(X, E, H, U, rng):
    # probability on the volume coordinate
    v = (X / (X + H)) ** B * U
    selected = v[E <= X][:HALF]
    if len(selected) != HALF:
        raise ValueError("too few accepted samples")
    x = 2**-B
    mid = int(np.sum(v <= x))
    pad = radial.tail(3) * 2
    width = sqrt(log(2 * 4 / 0.005) / (2 * N)) + pad
    bands = []
    for frac in (0.25, 0.125, 0.0625):
        h = x * frac
        count = int(np.sum((v > x - h) & (v <= x + h)))
        center = mid / N - count / (2 * frac * N)
        l, u = radial.bounds(x, h, [(0, 0)] * 3)[1]
        radius = width + (width + pad) / (2 * frac)
        bands.append(
            [frac, count, 1 - center, 1 - center - u - radius, 1 - center - l + radius]
        )
    lo = max(row[3] for row in bands)
    hi = min(1, min(row[4] for row in bands))
    # Integration by parts with s in [1,2], weighting s^(b-2).
    y = v ** (1 / B)
    a = 2 ** (B - 1)
    t = (1 + rng.random(N) * (a - 1)) ** (1 / (B - 1))
    score = (
        (2 * a + 2) * (y <= 0.5)
        - 1
        - 3 * a * (y <= 1 / 3)
        + (a - 1) * (y <= 1 / (1 + t))
    )
    top = float(score.mean())
    bot = float(2 * a * np.mean(selected <= x) - 1)
    assert score.min() >= -1.00001 and score.max() <= 3 * a + 0.00001
    err1 = (3 * a + 1) * sqrt(log(4 / 0.005) / (2 * N)) + (6 * a + 2) * pad
    err2 = 2 * a * (sqrt(log(4 / 0.005) / (2 * HALF)) + radial.bias("selected3", 1))
    assert 0 < lo < hi and bot > err2
    return {
        "mid": mid,
        "bands": bands,
        "acceptance": [lo, hi],
        "bill": [1 / hi, 1 / lo],
        "shifted": [
            top,
            bot,
            top / bot,
            err1,
            err2,
            (top - err1) / (bot + err2),
            (top + err1) / (bot - err2),
        ],
    }


def run(times, inputs):
    result = blind(*sample())
    result["design"] = [N, HALF, SEED]
    return result
