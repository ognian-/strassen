"""Price all designations via simultaneous private unit columns."""

from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
from sympy import Matrix

from ..fiftyfour import _addresses as ad
from ..fiftysix import pivots as pv
from ._donors import details, every
from .closing import compile_solver
from .twelve import schedules

REQUIRES = ("basisstop",)


def family(exe, G, P):
    X = abs(P @ G)
    t = " ".join(map(str, [*X.shape, *X.flat]))
    lines = check_output([exe], input=t, text=True).splitlines()
    result = []
    for r, line in enumerate(lines):
        n, top, *rest = map(int, line.split())
        data = {"families": n, "covered": top}
        if n:
            rows, cols = rest[:r], rest[r:]
            assert np.array_equal(X[np.ix_(rows, cols)], np.eye(r))
            assert int((X[rows] == 1).any(axis=0).sum()) - r == top
            data["multipliers"] = P[rows].tolist()
            data["spares"] = cols
        result.append(data)
    return result


def certify(exe, G, A, s, low, high):
    assert max(s[:, 0]) <= low
    box, P = every(G, high)
    cost = abs(P @ G).max(axis=1)
    records = []
    for h in range(low, high + 1):
        pool = P[cost <= h]
        F = family(exe, G, pool)
        bound = 429 - max(y["covered"] for y in F)
        full = F[-1]
        one = {"cap": h, "relations": len(pool), "classes": F, "lower": bound}
        if full["families"]:
            B = full["spares"]
            assert abs(Matrix(G[:, B]).det()) == 1
            move = [a for a in range(6) if 429 + a not in B] + sorted(
                j for j in B if j < 429
            )
            witness = details(G, A, s, move)
            assert (
                witness["service"][0] == 429 - full["covered"]
                and witness["service"][1] <= h
            )
            one["upper"] = witness
        records.append(one)
    return {"box": box, "caps": records}


def run(times, inputs):
    result = {}
    trials = []
    for name, _end, W, offer in schedules(inputs):
        R, A = ad.inverse(7, W)
        G = np.column_stack([R[offer], -np.eye(6, dtype=int)])
        trials.append((name, G, A))
    sol, _ = pv.minima([g[1] for g in trials])
    with TemporaryDirectory() as loc:
        exe = compile_solver(loc, "_private")
        for (name, G, A), s in zip(trials, sol, strict=True):
            t = perf_counter()
            result[name] = certify(exe, G, A, s, 13 if name == "old" else 15, 16)
            times[name] = perf_counter() - t
    return result
