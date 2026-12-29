"""Choose a physical bank before one missing record and the requested class."""

from itertools import combinations

import numpy as np

from ..fiftysix._oriented import board
from ..fortyseven.common import get, past
from .supply import UNITS, probe

REQUIRES = ("supply",)


def robust(X, late):
    """For each pairing choose an inventory allowing some service after every loss."""
    large = np.maximum(X.max(axis=0), late)
    small = np.maximum(X.min(axis=0), late)
    return np.maximum(large, small + (small > 0))


def prices(X, fixed):
    table = []
    for k in range(1, len(X) + 1):
        values = []
        for F in combinations(range(len(X)), k):
            inventory = robust(X[list(F)], fixed)
            charge = int(inventory.sum())
            values.append([charge, list(F)])
            assert np.all(inventory >= fixed + (fixed > 0))
        v = min(values)
        table.append([k, len(values), *v])
    return table


def run(times, inputs):
    S = get("supply", inputs)
    _, W, _o, _r, P = board(7)
    A = W[P[:, 0]]
    v = np.array(past(56, "radiallag")["14"]["mixed"]["2/8"]["witness"])
    late = abs(A[:, -1])
    bound = S["costs"][-1]
    result = {"cap": bound, "classes": []}
    all_reps = []
    for k in UNITS:
        reps, proof, tally = probe(A, v, k, bound)
        result["classes"].append([k, tally, proof])
        for z in reps:
            all_reps.append([int(abs(A @ z).sum()), k, z])
    order = sorted(all_reps)
    X = np.stack([abs(A @ z) for _, _, z in order])
    result["lifts"] = order
    result["alone"] = prices(X, np.zeros_like(late))
    result["joint"] = prices(X, late)
    # A sharper bound when even the best pair cannot be housed at that price.
    result["pair_floor"] = min(
        [int(np.maximum(X[i], X[j]).sum()), i, j]
        for i, j in combinations(range(len(X)), 2)
    )
    basis = abs(A).max(axis=1)
    result["named"] = [int(basis.sum()), int((basis + (basis > 0)).sum())]
    result["full"] = prices(X, basis)
    return result
