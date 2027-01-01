"""LXI. Renewal by an ordered lock and the price of an unlabelled variation."""

from functools import cache
from itertools import product
from math import log, prod

import numpy as np
from scipy.integrate import quad

from ..fiftyeight import radial
from ..fiftynine.shortbands import LIMITS, cdf
from ..sixty.receive import A, issued
from .aperture import output


def beta(b, v, z, clock):
    if not clock:
        span = -log(z) * z**b if v == b else (z**v - z**b) / (b - v)
        return b * span + 2 * b * z**b / (2 * b - v)

    def f(t):
        return t ** (b - 1) * ((1 + t / z) ** (-v) + (t + 1 / z) ** (-v))

    return b * b / (2 * b - v) * quad(f, 0, 1, epsrel=1e-13, epsabs=1e-14)[0]


@cache
def slopes(b, clock):
    c0, c1 = (beta(b, v, 1, clock) for v in (A, A + 1))
    u, v = beta(b, A, 0.5, clock) / c0, beta(b, A + 1, 0.5, clock) / c1
    assert u > v
    return u, v, (u - v) * c1 / c0


@cache
def grid(y, law, n):
    t, w = radial.nodes(n)
    ell = -log(y)
    x = ell * t * t
    return x, cdf(np.exp(-x), law, n) * 2 * t * ell * w


def marginal(y, b, law, n):
    x, v = grid(y, law, n)
    return y**b * (1 + b * (v @ np.exp(b * x)))


def lock(b, y, law, clock, m=48, n=80):
    """E[K_1], E[K_{1/2}], retaining the true clipping in the second coordinate."""
    if not clock:
        h1, h2 = (marginal(x, b, law, n) for x in (y / 2, y))
        k = marginal(y, 2 * b, law, n)
        return k, h1 + (k - h2) * 2 ** (-b)

    def bins(t):
        u, w = radial.nodes(m)
        ell = -log(t)
        x = ell * u * u
        returns = np.concatenate(([0.0], np.expm1(x)))
        masses = np.concatenate(([1.0], 2 * b * ell * u * w * np.exp(b * x))) * t**b
        assert abs(sum(masses) - 1) < 1e-11
        return returns, masses

    def read(z):
        x, u = bins(y)
        t, v = bins(z * y)
        code = "original5" if law == "time" else "selected3"
        return float(u @ radial.law(x[:, None] + t, code, n) @ v)

    return read(1.0), read(0.5)


def paid(b, h, law, clock, m=48, n=80):
    hs = [marginal(h * j, b, law, n) for j in (1, 2, 4)]
    # Independent packets in two calendar cycles.
    panel = (
        ((0.89, 0.71), (0.8, 0.03), (0.41, 0.89)),
        ((0.22, 0.19), (0.95, 0.84), (0.5, 0.12)),
    )
    ratios = []
    for j in (1, 2):
        k, partner = lock(b, h * 2**j, law, clock, m, n)
        t = hs[j]
        p = hs[j - 1]
        r = sum(row[j][0] * t for row in panel)
        x = sum(row[j - 1][0] * p * p for row in panel) / sum(
            row[j - 1][0] * p for row in panel
        )
        matched = sum(g * rho * (k - t * t) for g, rho in (row[j] for row in panel))
        mixed = sum(
            g * (rho * partner + (1 - rho) * t * p)
            for g, rho in (row[j] for row in panel)
        )
        ratio = (mixed - r * x) / matched
        assert abs(ratio - (partner - t * p) / (k - t * t)) < 2e-13
        ratios.append(ratio)
    carrier = min((False, True), key=lambda c: abs(slopes(b, c)[0] - ratios[0]))
    assert carrier == clock
    u, _, s = slopes(b, carrier)
    raw = (ratios[0] - u) / (2 * h * s)
    est = raw
    if b == 2:
        est = (2**1.5 * raw - (ratios[1] - u) / (2 * h * s)) / (2**1.5 - 2)
    offset = A if carrier else 0
    return [ratios[0], raw + offset, est + offset]


def temporal(b, h):
    """A two-threshold latent gain mixture. Inspect moment loss before the limit."""
    d = 1 / 16
    bump = b * d ** (A + 1) / (2 * (A + 1 - b) * (1 - 2 ** (-b)))

    def offset(m, y):
        return bump * ((h * np.arange(1, 5) / (d * (1 + y))) ** m)

    x, y = [issued(b, h, c) for c in (2.0, 3.0)]
    p, q = [issued(2 * b, h, c) for c in (2.0, 3.0)]
    # Add compensating masses at 2d in the first law, at d in the second.
    x += offset(b, 1)
    y += offset(b, 0) + 0.5 * d ** (A + 1) * (
        (h * np.arange(1, 5) / d) ** b - (h * np.arange(1, 5)) ** b
    )
    y -= bump * (h * np.arange(1, 5)) ** b
    x -= bump * (h * np.arange(1, 5)) ** b
    p += offset(2 * b, 1) - bump * (h * np.arange(1, 5)) ** (2 * b)
    q += (bump + 0.5 * d ** (A + 1)) * (
        (h * np.arange(1, 5) / d) ** (2 * b) - (h * np.arange(1, 5)) ** (2 * b)
    )
    r = (p - x * x) * y / ((q - y * y) * x)
    warp = 4 * max(abs(r[:2] - 1))
    a = (r - 1) / warp
    assert 0 < warp < 0.5

    def values(i, u):
        h0 = (x, y)[i]
        k = (p, q)[i]
        g = 0.6 * (1 + a * u) * x / h0
        rho = 0.3 * (1 + u * warp * i)
        return np.stack(
            (g * h0, g * h0 * h0, g * (h0 * h0 + rho * (k - h0 * h0))), axis=1
        )[:2].reshape(-1)

    pairs = [[values(i, s) for s in (-1, 1)] for i in (0, 1)]
    delta = np.diff(np.mean(pairs, axis=1), axis=0)[0].reshape(-1, 3)
    assert np.max(abs(delta[:, 0])) < 1e-15
    assert np.max(abs(delta[:, 1] - delta[:, 2])) < 1e-15
    # Conditional refresh. A switch of a latent sign costs twice its displacement.
    paid = []
    for lo, hi in zip(*pairs[1], strict=True):
        expected = 0.0
        for u, v in ((lo, hi), (1 - lo, 1 - hi)):
            larger = max(u, v)
            switch = abs(u - v) / (2 * larger)
            assert abs(larger * (1 - switch) - (min(u, v) + larger * switch)) < 1e-14
            expected += larger * switch / 2
        assert abs(expected - abs(lo - hi) / 2) < 1e-15
        paid.append(2 * warp * expected)
    bits = list(product((0, 1), repeat=6))

    def pmf(i, data):
        return (
            sum(
                prod(v if z else 1 - v for z, v in zip(data, r, strict=True))
                for r in pairs[i]
            )
            / 2
        )

    div = sum((pmf(0, x) - pmf(1, x)) ** 2 / pmf(0, x) for x in bits)

    def two(i):
        # Difference between the matched contrast and the fresh paired reading,
        # observed at the same time as the other single.
        return sum(x[3] * (x[2] - x[1]) for x in pairs[i]) / 2

    return {
        "variation_over_h": warp / h,
        "max_refresh_per_hH": max(paid) / (h * x[0]),
        "single_joint_moment": two(1) - two(0),
        "normalized_chi_square": div / (h ** (2 + 2 * A) + h**2 * x[0] * h**A),
    }


def run():
    views = []
    for b in (2.0, 2.5, 3.0):
        for clock in (False, True):
            for law, c in LIMITS.items():
                if clock and law == "weight":
                    continue
                rows = [paid(b, 2.0**-k, law, clock) for k in (10, 14)]
                check = paid(b, 2.0**-14, law, clock, 56, 96)
                assert abs(check[-1] - rows[-1][-1]) < 0.0002
                assert abs(check[-1] - c) < 0.05
                views.append(
                    {
                        "b": b,
                        "law": law,
                        "clock": clock,
                        "truth": c,
                        "h^-1=1024,16384": rows,
                        "fine_check": check,
                    }
                )
    return {
        "laws": views,
        "limits_and_slopes": [
            [b, *slopes(b, False), *slopes(b, True)] for b in (2.0, 2.5, 3.0)
        ],
        "latent": [
            [b, k, temporal(b, 2.0**-k)] for b in (2.0, 2.5, 3.0) for k in (10, 14)
        ],
    }


if __name__ == "__main__":
    output(run)
