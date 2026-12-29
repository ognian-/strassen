"""Replay a finite experiment on Platt's archived zeta ordinates.

Input data remain with LMFDB. Use a one-thread BLAS for reproducibility.
"""

import argparse
import hashlib
import json
from pathlib import Path

import mpmath as mp
import numpy as np
from scipy.special import lambertw

from . import covariance, zeta_bands

BETA = (0.5, 1.0, 1.5)
HEIGHTS = (32, 256, 1024, 4096, 16384, 100000)
SHIFT = (-2, -1, -0.5, 0, 0.5, 1, 2)
LABELS = (2, 6, 9, 97)
K = 4 * np.pi
DATA = "af8ca55fa1cca4d07d42e9e93511c91760d07d96d2053aa673d5c6b8e29451f1"
FILE = (
    Path(__file__).resolve().parents[3]
    / "artifacts/campaign57_pilot/gln_ordinates.json"
)


def read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == DATA
    a, b = np.loadtxt(path, unpack=True)
    assert np.array_equal(a, np.arange(1, 100001)) and np.all(np.diff(b) > 0)
    assert np.array_equal(b[:33], np.array(zeta_bands.source(), float))
    return b


def density(n):
    v = np.arange(1, n + 1) - 7 / 8
    return 2 * np.pi * v / lambertw(v / np.e).real


def profile(beta, s):
    """Truncated integral, from the entire Taylor series after cancelling orders 0 and 1."""
    with mp.workdps(65):
        y = 4 * mp.pi
        s = mp.mpf(s)
        a = y ** (-beta)
        total = mp.mpc(0)
        for j in range(1, 261):
            a *= 1j * y / j
            if j < 2:
                continue
            h = a * (s**j - ((s + 1) ** j + (s - 1) ** j) / 2) / (j - beta)
            total += h
        assert abs(h) < mp.mpf("1e-74")
        return complex(total)


def shape(beta, s):
    return (abs(s + 1) ** beta + abs(s - 1) ** beta - 2 * abs(s) ** beta) / 2


def weights(g):
    t = K / g[-1]
    a = 2 * np.sin(g * t / 2) ** 2
    W = np.array([a / (0.25 + g * g) ** ((1 + b) / 2) for b in BETA])
    return t, W


def measurements(g, x, norm):
    t, W = weights(g)
    d = W.sum(axis=1)
    D = 2 * np.pi * d / (np.power(t, np.array(BETA)) * norm)
    out = np.zeros((len(BETA), len(x)))
    # Strips to avoid materializing a matrix of 25.6 million angles.
    for i in range(0, len(x), 8):
        out[:, i : i + 8] = W @ np.cos(g[:, None] * x[i : i + 8])
    return -np.log(1 / t) * out / d[:, None], -D[:, None] * out / d[:, None], D


def scores(y, target):
    err = y - target[None, :]
    nz = target != 0
    return (
        np.stack(
            (
                1 - (err * err).sum(axis=1) / (target @ target),
                np.sqrt((err[:, nz] ** 2).mean(axis=1)),
                np.sqrt((err[:, ~nz] ** 2).mean(axis=1)),
                np.abs(err).max(axis=1),
            ),
            axis=1,
        )
        .round(8)
        .tolist()
    )


def target(n):
    v = covariance.weights(n)
    return np.array([np.log(p) / np.sqrt(i) if p else 0 for i, p in enumerate(v)][2:])


def orthogonal(g, base):
    n = len(g)
    grids = {"platt": g, "density": density(n)}
    x = np.log(np.arange(2, 257))
    r = target(256)
    result = []
    for j in HEIGHTS:
        blocks = {}
        if j < n:
            grids["midpoints"] = (g[:j] + g[1 : j + 1]) / 2
        else:
            del grids["midpoints"]
        for tag, w in grids.items():
            w = w[:j]
            y, z, D = measurements(w, np.append(x, np.log(1.5)), base)
            blocks[tag] = {
                "log": scores(y[:, :-1], r),
                "calibrated": scores(z[:, :-1], r),
                "controls_at_3_over_2": np.stack((y[:, -1], z[:, -1]), axis=1)
                .round(8)
                .tolist(),
                "self_scale": D.round(8).tolist(),
            }
            if tag == "platt":
                blocks[tag]["selected"] = z[:, np.array(LABELS) - 2].round(8).tolist()
        result.append({"M": j, "tau": round(K / g[j - 1], 12), "measurements": blocks})
    return result


def traveling(g, profiles):
    t, W = weights(g)
    norm = profiles[:, SHIFT.index(0)].real
    W *= (-2 * np.pi / (np.power(t, np.array(BETA)) * norm))[:, None]
    p = profiles / norm[:, None]
    forecast = target(max(LABELS))
    result = {}
    for n in LABELS:
        base = forecast[n - 2]
        raw = W @ np.exp(1j * g[:, None] * (np.log(n) + t * np.array(SHIFT)))
        expected = base * p
        result[str(n)] = {
            "observed": np.stack((raw.real, raw.imag), axis=-1).round(8).tolist(),
            "max_complex_error": np.max(np.abs(raw - expected), axis=1)
            .round(8)
            .tolist(),
            "central_target": round(float(base), 10),
        }
    return result


def run(path):
    g = read(path)
    profiles = np.array([[profile(b, s) for s in SHIFT] for b in BETA])
    norm = profiles[:, SHIFT.index(0)].real
    p = profiles / norm[:, None]
    return {
        "input_sha256": DATA,
        "max_ordinate": float(g[-1]),
        "columns": ["score", "rmse_prime_powers", "rmse_others", "max_abs"],
        "beta": BETA,
        "labels": LABELS,
        "shifts": SHIFT,
        "I": norm.round(10).tolist(),
        "predicted_normalized": np.stack((p.real, p.imag), axis=-1).round(8).tolist(),
        "infinite_real": np.array([[shape(b, s) for s in SHIFT] for b in BETA])
        .round(8)
        .tolist(),
        "panels": orthogonal(g, norm),
        "displacements": traveling(g, profiles),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("zeros", type=Path)
    cli.add_argument("--out", type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error("requires assertions")
    raw = (
        json.dumps(run(args.zeros), indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode()
    if args.out:
        assert args.out.resolve() != FILE.resolve()
        args.out.write_bytes(raw)
    else:
        assert FILE.read_bytes() == raw
    print(len(raw), hashlib.sha256(raw).hexdigest())
