"""Independent and reused exponentials, paid angular readings and corrections."""

import json
from math import exp, log, sqrt

import numpy as np
from scipy.special import betaln

from ..fiftyeight import radial
from .bands import HALF, B, N, sample

REQUIRES = ("bands",)


def readings(X, E, H, U, rng):
    rows = []
    for h in (1, 16, 256, 4096):
        ok = E <= X / h
        w = X[ok]
        fresh = w / (w + H[ok])
        reused = w / (w + h * E[ok])
        assert min(reused) >= 0.5
        kernel = U[ok] ** (1 / B)
        rows.append(
            [
                h,
                int(ok.sum()),
                int(np.sum(fresh * kernel <= 0.65**2)),
                int(np.sum(reused * kernel <= 0.65**2)),
            ]
        )
    s = X / (X + H)
    accepted = E <= X
    taps = []

    def f(t):
        return 1 / (1 - 1j * (1 - t))

    def g(t):
        z = f(t)
        return z - 1j * t * z * z / B

    def avg(v):
        return [float(v.real.mean()), float(v.imag.mean())]

    for mask in (np.ones_like(accepted), accepted):
        S = s[mask][:HALF]
        x = S * U[mask][:HALF] ** (1 / B)
        choices = rng.integers(256, size=HALF)
        l = choices / 256
        r = l + 1 / 256
        hit = x <= (l + r) / 2
        report = g(1) - 256 * (g(r) - g(l)) * hit
        first = 1 - S
        estimate = -1 / B + (1 + 1 / B) * hit
        taps.append(
            {
                "direct_first": float(np.mean(first)),
                "first_estimate": float(np.mean(estimate)),
                "integrated": avg(f(S)),
                "integrated_estimate": avg(report),
                "membership_hits": int(hit.sum()),
            }
        )
    return {"walsh": rows, "taps": taps}


def high(name, h, n):
    # Ratio quadrature. s=1-exp(-v/h) gives an exponential kernel.
    a = 1.5
    C = (4 / 3) ** a * exp(-3 * np.euler_gamma)
    z, w = radial.nodes(n)
    v = 60 * z * z
    s = -np.expm1(-v / h)
    t = (1 - s) / s
    if name == "time":
        law = radial.law(t, "original5", n)
        base = C ** (5 / 3)
    elif name == "selected":
        law = radial.law(t, "selected3", n)
        base = C * a / (1 - float(radial.law(1, "original3", n)))
    elif name == "weight":
        # the same mass normalization cancels in the ratio
        v0, w0 = radial.nodes(48)
        y = s[:, None] * (v0**2)
        integral = radial.law((1 - y) / y, "original3", n) @ (2 * v0 * w0)
        law = s * (radial.law(t, "original3", n) - integral)
        base = C * a / (1 + a)
    else:
        raise ValueError(name)
    Q = float(np.sum(law * w * 120 * z * np.exp(-v)))
    scaled = Q / (base * h * exp(betaln(3.5, h)))
    return (1 - scaled) * (h + 3.5) / 3.5


def endpoint(name):
    result = []
    for t in (2**-10, 2**-5, 1, 2**5, 2**10):
        r = 1 / sqrt(1 + t)
        x = r**5
        val = radial.hit(r, name)
        F = float(radial.law(t, name))
        steps = []
        for frac in (0.5, 0.25, 0.125, 0.0625):
            h = min(x, 1 - x) * frac
            Y = []
            for q in (x - h, x, x + h):
                y = radial.hit(q**0.2, name)
                Y.append((y - 1e-6, y + 1e-6))
            lo, hi = radial.bounds(x, h, Y)[1]
            assert lo <= F <= hi
            steps.append([frac, hi - lo])
        result.append([t, val, F, min(steps, key=lambda row: row[1])])
    return result


def run(times, inputs):
    # The acceptance ledger is opened only after the external prediction.
    pred = json.loads((inputs / "bands.json").read_text())
    high_rows = []
    for name in ("time", "weight", "selected"):
        for h in (256, 4096, 65536):
            u, v = high(name, h, 80), high(name, h, 128)
            assert abs(u - v) < 1e-4
            high_rows.append([name, h, u, v])
    x, e, h, u, rng = sample()
    original = readings(x, e, h, u, rng)
    ordinary = readings(
        rng.gamma(3, size=N),
        rng.exponential(size=N),
        rng.exponential(size=N),
        rng.random(N),
        rng,
    )
    bill = N / original["walsh"][0][1]
    assert pred["bill"][0] <= bill <= pred["bill"][1]
    return {
        "corrections": high_rows,
        "original": original,
        "ordinary": ordinary,
        "proposal_bill": bill,
        "ordinary_limit": radial.exact(0.65, 8),
        "uniform_limit": 0.65**5,
        "precision": {name: endpoint(name) for name in ("original3", "selected3")},
        "trials": N,
        "error_proxies": [
            2.2 * sqrt(2 * log(16 / 0.01) / HALF) + 2.2 / 512,
            1.4 * sqrt(log(8 / 0.01) / (2 * HALF)) + 1.4 / 512,
        ],
    }
