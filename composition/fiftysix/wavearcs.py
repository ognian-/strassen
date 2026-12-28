"""Orthogonal changes of the centring scale on the supplied ordinate panels."""

from time import perf_counter

import numpy as np

from ..fiftyfive import ulamfields as lv
from .wavekeys import BANDS, read

REQUIRES = ("wavekeys",)
FIELDS = ("cumulative", "prime", "odd")


def components(x, z, keep):
    n = len(x)
    w = keep.reshape(8, -1).sum(axis=1)
    means = np.stack(
        ((x * keep).reshape(8, -1).sum(axis=1), (z * keep).reshape(8, -1).sum(axis=1)),
        axis=0,
    )
    assert n % 8 == 0 and w.min() > 0

    def aggregate(mode):
        rows = np.array([means[:, mode == j].sum(axis=1) for j in np.unique(mode)])
        sizes = np.array([w[mode == j].sum() for j in np.unique(mode)])
        return (rows.T / sizes) @ rows

    side = np.arange(8)
    raw = np.array(
        [[x[keep] @ x[keep], x[keep] @ z[keep]], [x[keep] @ z[keep], z[keep] @ z[keep]]]
    )
    parts = np.stack((aggregate(side * 0), aggregate(side % 2), aggregate(side), raw))
    return np.diff(parts, axis=0, prepend=np.zeros((1, 2, 2)))


def summary(s):
    out = []
    for score in s:
        rows = []
        for a, b in zip(score, np.cumsum(score[::-1], axis=0)[::-1], strict=True):
            y, c, z = [b[0, 0], b[1, 0], b[1, 1]]
            rows.append(
                [
                    lv.rounded(x)
                    for x in (
                        a[0, 0],
                        2 * a[0, 1] - a[1, 1],
                        y,
                        2 * c - z,
                        (2 * c - z) / y,
                    )
                ]
            )
        out.append(rows)
    return dict(zip(FIELDS, out, strict=True))


def run(times, inputs):
    result = {}
    stamp = perf_counter()
    p, weights = lv.arithmetic((2 * BANDS[-1][1] + 1) ** 2 + 1)
    keys = read(inputs)
    times["arithmetic"] = perf_counter() - stamp
    for a, b in BANDS:
        stamp = perf_counter()
        base = weights[: (2 * a - 1) ** 2 + 1].sum(dtype=np.longdouble)
        panels = {
            k: np.asarray(keys[k]["panels"]["zero"], dtype=float)
            for k in ("fixed", str(a))
        }
        rows = {(c, k): np.zeros((3, 4, 2, 2)) for c in (1, 2) for k in panels}
        for r in range(a, b + 1):
            block = (2 * r - 1) ** 2
            n = 8 * r
            obs = {c: lv.geometry(r, c, p, weights, base) for c in (1, 2)}
            for key, frequency in panels.items():
                x = block + np.arange(n + 2) + 0.5
                t = frequency[:, None]
                # Real part of the unnormalised contribution.
                wave = (
                    -2 * np.exp((0.5 + 1j * t) * np.log(x)) / (0.5 + 1j * t)
                ).real.sum(axis=0)
                for c, item in obs.items():
                    labels, _, _, _, wheel, logged, _, residue = item
                    z = wave[c : c + n] / np.sqrt(labels + 0.5)
                    delta = np.diff(wave[c - 1 : c + n]) * wheel
                    allsites = np.ones(n, dtype=bool)
                    for d, (signal, test, keep) in enumerate(
                        (
                            (residue, z, allsites),
                            (logged - wheel, delta, allsites),
                            (logged - wheel, delta, labels % 2 == 1),
                        )
                    ):
                        rows[c, key][d] += components(signal, test, keep)
            base += weights[block + 1 : block + 1 + n].sum(dtype=np.longdouble)
        result[str(a)] = {
            f"{c}/" + ("fixed" if key == "fixed" else "scaled"): summary(v)
            for (c, key), v in rows.items()
        }
        times[str(a)] = perf_counter() - stamp
    return result
