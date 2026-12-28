"""When moving sites cures a limiting wave singularity."""

from time import perf_counter

import mpmath as mp
import numpy as np
from sympy import Matrix

from ..fiftyfive._ulamsites import rings, rounded
from ..fiftyfive.ulamrank import diagrams, matrix
from .siteaddress import schedules, table
from .splitdegree import rank
from .wavekeys import BANDS, read

REQUIRES = ("wavekeys",)


def grid_certificate(m, v):
    x = 8 * np.arange(2 * m) + v
    d = len(diagrams(m))
    phases = [pow(195, j, 1543) for j in range(1, d + 1)]
    assert pow(195, 257, 1543) == 1
    A = Matrix(
        [
            [
                int(
                    np.prod(
                        [
                            (pow(q, int(x[i]), 1543) - pow(q, int(x[k]), 1543))
                            for i, k in M
                        ],
                        dtype=object,
                    )
                )
                % 1543
                for M in diagrams(m)
            ]
            for q in phases
        ]
    )
    return int(A.det()) % 1543


def jets(m, v):
    T, _, P, _, _ = table(m)
    e = T.sum(axis=1) - T[0].sum()
    R = np.eye(m * m + 1, dtype=np.int64)[e].T
    # 4m times the coefficient of 1/r in mr log n_i, up to a common constant.
    W = (2 * (2 * m * T - T * T) + m * m * 6 * np.array(v)[T]).sum(axis=1)
    groups = [(R * (W**i)) @ P for i in range(3)]
    result = [rank(np.vstack(groups[:i])) for i in (1, 2, 3)]
    assert result[-1] == P.shape[1] and result[0] < P.shape[1]
    return result


def numeric(m, sites, omega):
    indices = np.array(diagrams(m))
    x = sites[indices[:, :, 0]]
    y = sites[indices[:, :, 1]]
    theta = np.log1p((x - y) / y) / 2
    A = np.prod(2 * np.sin(np.asarray(omega)[:, None, None] * theta), axis=-1)
    s = np.linalg.svd(A, compute_uv=False)
    if s[-1] * 1e10 < s[0]:
        with mp.workdps(45):
            t = mp.matrix(
                [
                    [
                        mp.fprod(
                            2
                            * mp.sin(
                                mp.mpf(float(g))
                                * mp.log(mp.mpf(int(sites[i])) / int(sites[j]))
                                / 2
                            )
                            for i, j in M
                        )
                        for M in diagrams(m)
                    ]
                    for g in omega
                ]
            )
            q = mp.svd_r(t, compute_uv=False)
            s = [float(u) for u in q]
    return [rounded(s[-1]), rounded(s[0] / s[-1])]


def rows(m, a, b, keys):
    r, h = next(rings(a, b, m))
    first = (2 * r - 1) ** 2 + 2
    d = len(diagrams(m))
    grid = np.arange(1, 129) * (16 * np.pi * m * r / 257)
    panels = {k: np.array(v, dtype=float) for k, v in keys[str(a)]["panels"].items()}
    panels.update({"first": grid[:d], "full": grid})
    out = {"radius": r, "first": first}
    for key, v in schedules(m):
        base = first + h * np.arange(2 * m)
        out[key] = [
            {k: numeric(m, base + w * np.array(v), p) for k, p in panels.items()}
            for w in (6, 6 * (h // 48))
        ]
    return out


def run(times, inputs):
    result = {}
    keys = read(inputs)
    for m in (3, 4):
        stamp = perf_counter()
        exact = {}
        for key, v in schedules(m):
            code = grid_certificate(m, v)
            d = rank(matrix(list(map(int, 8 * np.arange(2 * m) + v))))
            exact[key] = [d, code, jets(m, v)]
        times[f"exact{m}"] = perf_counter() - stamp
        out = {"exact": exact}
        for a, b in BANDS:
            stamp = perf_counter()
            out[str(a)] = rows(m, a, b, keys)
            times[f"sv{m}_{a}"] = perf_counter() - stamp
        result[str(2 * m)] = out
    return result
