"""LX. Fractional inversion with nested replies and the three radial clocks."""

import itertools
from fractions import Fraction as Q
from math import ceil, log2

import mpmath as mp
import numpy as np
from scipy.special import betaincc, sici

from .drift import emit

TARGETS = (Q(125, 42), Q(25, 6), Q(65, 12))
NAMES = ("weight", "time", "selection")
ALPHA = 2.5


def beta(a, k):
    with mp.workdps(35):
        return float(mp.beta(a, k))


def psi(t):
    """The original clock via integration by parts and the sine integral."""
    z = np.sqrt(0.75 * t)
    si, ci = sici(z)
    return np.euler_gamma + np.log(z) - ci * np.cos(z) + (np.pi / 2 - si) * np.sin(z)


def nodes(n):
    z, w = np.polynomial.legendre.leggauss(n)
    return (1 + z) / 2, w / 2


def cdf(s, index, n):
    """Unnormalized. Neither amplitude is used by the decision."""
    t = (1 - s) / s
    a = psi(t)
    if index == 1:
        return np.exp(-5 * a)
    if index == 2:
        return -np.exp(-3 * a) * np.expm1(-3 * (psi(t + 1) - a))
    assert index == 0
    z, w = nodes(n // 2)
    y = s[:, None] * z**2
    tail = np.exp(-3 * psi((1 - y) / y)) @ (2 * z * w)
    return s * (np.exp(-3 * a) - tail)


def read(index, h, limit, n):
    """Full moment and discarded terms outside [0,limit) for the band h,2h."""
    z, w = nodes(n)
    v = 60 * z * z
    w = w * 120 * z
    s = -np.expm1(-v / h)
    full = np.sum(cdf(s, index, n) * w * np.exp(-v))
    s = -np.expm1(-v / limit)
    h0 = h / limit
    t = np.exp(-h0 * v)
    direct = h0 * t * (1 - 2 * t) * betaincc(ALPHA, limit, s)
    density = s ** (ALPHA - 1) * np.exp(-v) / (limit * beta(ALPHA, limit))
    tail = np.sum((direct + t * (1 - t) * density) * w * cdf(s, index, n))
    return float(full), float(tail)


def basis(h):
    def linear(d, j):
        return d * beta(d, j + 1)

    return tuple(linear(d, h) - linear(d, 2 * h) for d in (ALPHA, ALPHA + 1))


def estimate(h, r):
    a, b = basis(h)
    c, d = basis(2 * h)
    return (a - c * r) / (b - d * r)


def price(h, r, k):
    a, b = basis(h)
    c, d = basis(2 * h)
    bounds = []
    for i in (k - 1, k):
        if 0 <= i < 2:
            mid = float(TARGETS[i] + TARGETS[i + 1]) / 2
            val = (a - b * mid) / (c - d * mid)
            bounds.append((r - val if i == k else val - r) / (r + val))
    eps = max(0, min(bounds))
    return eps, None if eps == 0 else int(np.floor(-log2(eps))) + 1


def forecast(k, h, n):
    j = ceil(h**1.5)
    (a, c), (b, d), (e, _) = (read(k, x, j, n) for x in (h, 2 * h, 4 * h))
    assert 0 < c < a - b and 0 < d < b - e
    r = (a - b - c) / (b - e - d)
    eta, bits = price(h, r, k)

    def calc(x):
        return round(float(estimate(h, x)), 8)

    return {
        "name": NAMES[k],
        "h": h,
        "limit": j,
        "order": n,
        "full": calc((a - b) / (b - e)),
        "truncated": calc(r),
        "bands": [float(f"{x:.11g}") for x in (a - b - c, b - e - d)],
        "discarded": [float(f"{x:.9g}") for x in (c, d)],
        "gains": [calc(r * x) for x in (100001 / 99999, 99999 / 100001)],
        "tolerated_ppm": round(eta * 1e6, 5),
        "bits": bits,
    }


def acquired(j):
    """Sample nested replies by one common rank, without revealing the rank."""
    n = j**3
    seed = 603000 + j
    rng = np.random.default_rng(seed)
    cells = 1 << 52
    u = rng.integers(1, cells + 1, n)
    # P(L>h)=3/[4(h+1)(h+2)(h+3)].
    h = np.arange(j, dtype=np.int64)
    limits = 3 * cells // (4 * (h + 1) * (h + 2) * (h + 3))
    lower = np.zeros(n, dtype=np.int64)
    upper = np.full(n, j + 1, dtype=np.int64)
    charges = [0, 0]

    def ask(t, mask):
        flag = u[mask] <= limits[t]
        charges[0] += int(flag.size)
        charges[1] += int(np.sum(1 + np.floor(np.log2(t + 1))))
        upper[mask] = np.where(flag, upper[mask], t + 1)
        lower[mask] = np.where(flag, t + 1, lower[mask])

    t = 1
    while t <= j:
        open_rows = upper == j + 1
        ask(np.full(int(open_rows.sum()), t - 1), open_rows)
        t *= 2
    while (open_rows := (upper - lower > 1)).any():
        ask((upper[open_rows] + lower[open_rows]) // 2 - 1, open_rows)
    counts = np.bincount(lower, minlength=j + 1)
    co = [Q(1)]
    for k in range(1, j):
        co.append(co[-1] * Q(2 * k + 1, 2 * k))
    steps = [Q(0)]
    for z in co:
        steps.append(steps[-1] + z)
    g = [Q(3, 4 * (k + 1) * (k + 2) * (k + 3)) for k in range(j)]
    mass = [1 - g[0]] + [x - y for x, y in itertools.pairwise(g)] + [g[-1]]

    def mean(t):
        return sum(a * b for a, b in zip(t, steps, strict=True))

    target = Q(1, 2)
    m = n // (j.bit_length() - 1)
    successes = int((rng.integers(4, size=m) != 0).sum())
    answer = Q(successes, m) - mean([int(v) for v in counts]) / n
    bias = Q(1, 4) - mean(mass)
    var = (
        sum(a * b * b for a, b in zip(mass, steps, strict=True)) - mean(mass) ** 2
    ) / n + Q(3, 16 * m)
    penalty = steps[-1] / cells

    def clean(x):
        return round(float(x), 12)

    return {
        "n": n,
        "limit": j,
        "seed": seed,
        "calibrations": m,
        "successes": successes,
        "histogram": counts.tolist(),
        "calls": charges[0],
        "digits": charges[1],
        "estimate": clean(answer),
        "target": clean(target),
        "bias": clean(bias),
        "variance": clean(var),
        "rounding": str(penalty),
    }


def thresholds(h, n):
    # Unknown overall amplitude. The two positive band gains need not agree.
    v = []
    for i in range(3):
        (a, c), (b, d), (e, _) = (
            read(i, x, ceil(h**1.5), n) for x in (h, 2 * h, 4 * h)
        )
        v.append((a - b - c) / (b - e - d))
    assert v[0] > v[1] > v[2]
    two = min((a**0.5 - b**0.5) / (a**0.5 + b**0.5) for a, b in itertools.pairwise(v))
    one = min((a - b) / (a + b) for a, b in itertools.pairwise(v))
    return {
        "h": h,
        "order": n,
        "both_unknown_ppm": round(two * 1e6, 5),
        "one_unknown_ppm": round(one * 1e6, 5),
    }


def run():
    return {
        "samples": [acquired(j) for j in (32, 64)],
        "thresholds": [thresholds(h, n) for h in (256, 4096, 65536) for n in (64, 96)],
        "laws": [
            forecast(k, h, n)
            for n in (64, 96)
            for k in range(3)
            for h in (256, 4096, 65536)
        ],
    }


if __name__ == "__main__":
    emit(run())
