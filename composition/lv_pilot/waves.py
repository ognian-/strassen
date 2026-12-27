"""Logarithmic phase on the integers, whole square rings and three spatial projections."""

import json
from collections import defaultdict
from math import log, pi

import mpmath as mp
import numpy as np
from sympy import sieve

from ..liv_pilot.shells import point

BANDS = ((32, 127), (128, 511), (512, 2047))


def ordinates():
    with mp.workdps(30):
        z = [mp.zetazero(j) for j in range(1, 34)]
        assert all(
            w.real == mp.mpf(".5") and abs(mp.zeta(w)) < mp.mpf("1e-25") for w in z
        )
        return [mp.nstr(w.imag, 24) for w in z]


def arithmetic(N):
    """Use the ordinary primes and all their positive powers through N."""
    p = np.fromiter(sieve.primerange(2, N + 1), dtype=np.int64)
    a = np.zeros(N + 1)
    a[p] = np.log(p)
    for t in p[p * p <= N].tolist():
        i = t * t
        while i <= N:
            a[i] = a[t]
            i *= t
    return np.cumsum(a, dtype=np.longdouble).astype(np.float64), p


def models(x, gamma):
    # x is already in log coordinates. Evaluate each real conjugate pair.
    for key, g in (("zeros", gamma[:-1]), ("midpoints", (gamma[1:] + gamma[:-1]) / 2)):
        z = np.zeros_like(x)
        for j, t in enumerate(g, 1):
            z -= (2 / np.hypot(0.5, t)) * np.cos(t * x - np.arctan2(t, 0.5))
            if j in (8, 32):
                yield f"{key}{j}", z.copy()


def probes(r):
    u = (np.arange(1, 2 * r + 1) - r) / r
    v = 1 - u * u
    # Extra curvature projection after the first run. Kill both lower moments.
    w = v * (u * u - (r * r - 1) / (5 * r * r))
    W = np.tile(np.array([u * v, v - v.mean(), w]), 4)
    W /= np.sqrt((W**2).sum(axis=1, keepdims=True))
    assert np.allclose(W.sum(axis=1), 0, atol=1e-12)
    assert np.allclose(W[0] @ W.T, [1, 0, 0])
    assert np.isclose(W[2] @ np.tile(u, 4), 0)
    assert np.array_equal(np.roll(W, 2 * r, axis=1), W)
    return W


def check_coordinates(r, W):
    # Independent spatial readout from the coordinates of the actual visited sites.
    a = (2 * r - 1) ** 2 + 1
    V = []
    for i in range(a, a + 8 * r):
        x, y = point(i)
        assert max(abs(x), abs(y)) == r
        t = y if x == r else -x if y == r else -y if x == -r else x
        V.append(t / r)
    t = np.asarray(V)
    f = 1 - t * t
    U = np.stack((t * f, f - f.mean(), f * (t * t - (t * t @ f) / f.sum())))
    U /= np.linalg.norm(U, axis=1, keepdims=True)
    assert np.allclose(W, U, rtol=1e-12, atol=1e-12)


def energy(T):
    return np.einsum("...i,...i->...", T, T)


def observe(Y, Z, W, r, radial, half):
    # Score the same predictions on each projection. No amplitude fitting.
    m = Y.mean()
    Q = Z.mean(axis=1)
    within = Z - Q[:, None]
    p = W @ (Y - m)
    q = within @ W.T
    shifted = np.roll(within, r // 2, axis=1) @ W.T
    scale = (8 * r) ** 0.5

    def sums(x, y):
        return np.array([np.broadcast_to(energy(x), len(Z)), energy(y), energy(y - x)])

    return np.stack(
        [
            sums(Y, Z),
            sums(np.array([m]) * scale, Q[:, None] * scale),
            sums(Y - m, within),
            sums(p[:1], q[:, :1]),
            sums(p[1:2], q[:, 1:2]),
            sums(p[2:], q[:, 2:]),
            sums(p[:1], shifted[:, :1]),
            sums(p[1:2], shifted[:, 1:2]),
            sums(p[2:], shifted[:, 2:]),
            sums(np.array([m]) * scale, radial[:, None] * scale),
            sums(np.array([m]) * scale, half[:, None] * scale),
            sums(Y, np.broadcast_to(radial[:, None], Z.shape)),
        ]
    )


KEYS = [
    "line",
    "ring_mean",
    "within",
    "odd",
    "even",
    "curve",
    "shift_odd",
    "shift_even",
    "shift_curve",
    "radius_double",
    "radius_single",
    "radial_only",
]


def band(a, b, psi, gamma):
    total = defaultdict(lambda: np.zeros((len(KEYS), 3, 4)))
    indices = np.arange(a, b + 1)
    radial = dict(models(np.log(2.0 * indices) * 2, gamma))
    half = dict(models(np.log(2.0 * indices), gamma))
    for j, r in enumerate(range(a, b + 1)):
        lo = (2 * r - 1) ** 2 + 1
        hi = lo + 8 * r + 1
        x = np.arange(lo, hi) + 0.5
        W = probes(r)
        if r in (a, b):
            check_coordinates(r, W)
        Y = (psi[lo:hi] - x + log(2 * pi) + 0.5 * np.log1p(-(x**-2))) / np.sqrt(x)
        Z = np.stack(list(dict(models(np.log(x), gamma)).values()))
        R = np.array([v[j] for v in radial.values()])
        H = np.array([v[j] for v in half.values()])
        for c in (1, 2):
            sl = slice(c - 1, c - 1 + 8 * r)
            total[c] += observe(Y[sl], Z[:, sl], W, r, R, H)

    def convert(T):
        assert np.allclose(T[0], T[1] + T[2], rtol=1e-10)
        D = {}
        for name, (u, v, e) in zip(KEYS, T, strict=True):
            D[name] = {
                "energy": round(float(u[0]), 9),
                "score": (1 - e / u).round(9).tolist(),
                "prediction_energy_ratio": (v / u).round(9).tolist(),
            }
        return D

    return {
        "radii": [a, b],
        "sites": (2 * b + 1) ** 2 - (2 * a - 1) ** 2,
        "centres": {c: convert(t) for c, t in total.items()},
    }


def run():
    roots = ordinates()
    psi, p = arithmetic((2 * BANDS[-1][1] + 1) ** 2 + 1)
    gamma = np.array(roots, dtype=float)
    return {
        "gamma": roots,
        "primes": len(p),
        "columns": list(dict(models(np.zeros(1), gamma))),
        "bands": [band(a, b, psi, gamma) for a, b in BANDS],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
