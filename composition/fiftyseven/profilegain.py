"""Radial quadratures and a prescribed smooth profile on integer triangles."""

from collections import Counter
from itertools import pairwise
from math import log, pi, sqrt

import numpy as np
from scipy.special import j0, j1

from ..fiftyfive import motiontraffic as base

REQUIRES = ("twotip",)

C = sqrt(base.LAMBDA / 3)
KAPPA = 4 * pi * sqrt(3)
CJ = log(2 * pi) - 1.5 * log(3)


def theta(n):
    v = 1.0
    total = 0.0
    for a in range(1, n + 1):
        v *= (3 * a - 1) * (3 * a - 2) / (9 * a * a)
        total += v / (3 * a)
    return total


def density(rho):
    s = base.ZERO * np.sqrt(rho)
    v = j0(s) ** 2
    t = j1(base.ZERO) ** 2
    return v / t, rho * (v + j1(s) ** 2) / t


def sweep(n):
    rho = (np.arange(n) + 0.5) / n
    h, F = density(rho)
    assert abs(h.mean() - 1) < 1 / n**2
    W = KAPPA * rho * h
    d = (rho - F) / W
    mass = (rho * h).mean()
    a = (0.5 - mass) / (KAPPA * mass)
    s = np.arange(1, n) / n
    z, zint = density(s)
    v = np.r_[0, np.cumsum((s - zint) / (KAPPA * s * z)) / n]
    v -= (v * h).sum() / h.sum()
    I = np.log(h / (1 - rho) ** 2).mean() - 2
    D = (d * d * W).mean()
    P3 = ((1 + h) * v * v).mean()
    simple = a * a * KAPPA * mass
    assert D > simple > 0
    assert abs((W * d).mean() + 0.5 - mass) < 1 / n**2
    return [float(x) for x in (I, D, P3, mass, a, simple)]


def prediction(L, row, th):
    I, D, P3, _, a, _ = row
    R = log(L)
    q = sqrt(L / R)
    beta = log(R) / 2 - log(C) + CJ + I + th
    b = beta - 1
    x = C * (1 - b / R)
    eta = 6 * x * x / R
    terms = [
        C * R,
        C * beta,
        -C * b * b / (2 * R),
        -6 * C**3 * D / R,
        (C * (b**3 - b * b) / 2 + 18 * C**3 * b * D - 36 * C**5 * P3) / R**2,
    ]
    return [q, x, eta * a, terms]


def patch(n, m, eps):
    grid = np.arange(-m, m) + 0.5
    x, y = grid[:, None] / m, grid[None, :] / m
    rho = 2 * pi / sqrt(3) * (x * x + y * y - x * y)
    i, j = np.where(rho < 1)
    u = rho[i, j]
    f = j0(base.ZERO * np.sqrt(u)) * (1 + eps * (1 - u))
    mass = np.round((f**2) * 10**12).astype(np.int64).tolist()
    count = n // 2 - len(mass)
    assert count > 0 and n % 2 == 0 and min(mass) >= 0
    total = sum(mass)
    v, r = zip(*(divmod(count * w, total) for w in mass), strict=True)
    order = sorted(range(len(mass)), key=lambda k: -r[k])
    added = set(order[: count - sum(v)])
    E = Counter()
    for k, (a, b) in enumerate(zip((i - m).tolist(), (j - m).tolist(), strict=True)):
        for t in ((a + 1, b), (a, b + 1)):
            for e in pairwise(((a, b), t, (a + 1, b + 1), (a, b))):
                E[e] += 1 + v[k] + (k in added)
    assert sum(E.values()) == 3 * n
    return E


def bills(n, row, th):
    q, x, amp, terms = prediction(3 * n, row, th)
    m0 = 2 * round(sqrt(C * q) / 2)
    m = 2 * round(sqrt(x * q) / 2)
    cases = {}
    for s, eps in dict.fromkeys([(m0, 0), (m, 0), (m, amp), (m, -amp)]):
        E = patch(n, s, eps)
        prices = base.prices(E)
        local, _, _, tree = prices["losses"]
        loss = (local + tree) / q
        cases[str(s) + ("+" if eps > 0 else "-" if eps < 0 else "=")] = [
            prices["sites"],
            prices["root_visits"],
            local,
            tree,
            round(loss, 7),
            round((tree - th * s * s) / s, 6),
            round(loss - sum(terms), 7),
        ]
    return {
        "n": n,
        "spans": [m0, m],
        "amp": round(amp, 8),
        "terms": [round(x, 8) for x in terms],
        "cases": cases,
    }


def run(times, inputs):
    # The numerical estimates do not enter any proof.
    th = theta(1 << 18)
    Q = [sweep(1 << j) for j in (10, 14, 18)]
    return {
        "theta_partial": round(th, 10),
        "constants": [[round(z, 10) for z in row] for row in Q],
        "diagnostics": [bills(1 << j, Q[-1], th) for j in (12, 16, 20, 22, 24, 26, 28)],
    }
