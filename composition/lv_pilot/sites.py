"""Supplementary direct comparison on the marked sites. The centre is one."""

import json

import numpy as np

from .waves import BANDS, arithmetic, energy, models, ordinates


def differences(logx, gamma):
    # The smooth main term has increment 1. Denormalize before differencing.
    return np.stack(
        [
            1 + np.diff(np.exp(0.5 * logx) * v - 0.5 * np.log1p(-np.exp(-2 * logx)))
            for v in dict(models(logx, gamma)).values()
        ]
    )


KEYS = ("site", "odd_within", "corners", "rotated_corners")


def readings(v, r):
    # The last site on each side is a corner. Ring starts on an even label.
    odd = v[..., 1::2]
    spread = odd - odd.mean(axis=-1, keepdims=True)
    by_side = spread.reshape(*spread.shape[:-1], 4, r)
    return (
        v - 1,
        spread,
        by_side[..., -1].mean(axis=-1, keepdims=True),
        by_side[..., r // 2 - 1].mean(axis=-1, keepdims=True),
    )


def band(a, b, psi, P, gamma):
    total = np.zeros((2, 4, 3, 4))
    for r in range(a, b + 1):
        m = (2 * r - 1) ** 2 + 1
        n = np.arange(m, m + 8 * r)
        logx = np.log(np.arange(m, m + 8 * r + 1) - 0.5)
        pred = readings(differences(logx, gamma), r)
        actual = (np.diff(psi[m - 1 : m + 8 * r]), P[n] * np.log(n))
        for i, v in enumerate(actual):
            for j, (p, t) in enumerate(zip(pred, readings(v, r), strict=True)):
                # For odd positions only use twice the smooth ambient intensity.
                q = p if j == 0 else 2 * p
                total[i, j, 0] += energy(t)
                total[i, j, 1] += energy(q)
                total[i, j, 2] += energy(q - t)

    def scores(arr):
        return {
            key: {
                "energy": round(float(e[0]), 12),
                "score": (1 - d / e).round(12).tolist(),
                "prediction_energy_ratio": (f / e).round(12).tolist(),
            }
            for key, (e, f, d) in zip(KEYS, arr, strict=True)
        }

    return {
        "radii": [a, b],
        "von_mangoldt": scores(total[0]),
        "log_prime": scores(total[1]),
    }


def run():
    gamma = np.array(ordinates(), dtype=float)
    psi, p = arithmetic((2 * BANDS[-1][1] + 1) ** 2)
    P = np.zeros(len(psi), dtype=bool)
    P[p] = True
    return {
        "columns": list(dict(models(np.zeros(1), gamma))),
        "bands": [band(a, b, psi, P, gamma) for a, b in BANDS],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
