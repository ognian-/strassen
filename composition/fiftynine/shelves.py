"""A sender chooses a small stock before a lost reading is served."""

import json
from collections import Counter
from itertools import combinations
from math import gcd
from tempfile import TemporaryDirectory

import numpy as np

from ._binmenu import divisors
from ._binprices import Instrument
from .kitcounts import exhaustive, solver

REQUIRES = ("binkit",)


def run(times, inputs):
    panel = json.loads((inputs / "binkit.json").read_text())[-1]
    B = Instrument(8)
    J, R = B.residues()
    extra = sorted(set(range(len(B.U))) - set(B.physical))
    g = np.asarray(B.index, dtype=np.int64)[J]
    A = R[extra].T
    one = np.gcd(A, g[:, None]) == 1
    joint = np.array(
        [v % q != 0 for v, b in zip(A, g, strict=True) for q in divisors(int(b))]
    )
    with TemporaryDirectory() as d:
        _, W = exhaustive(solver(d), len(extra), joint)
    prices = []
    for T in W:
        good = one[:, T].any(axis=1)
        hard = np.flatnonzero(~good)
        bills = []
        for j in hard:
            q = int(g[j])
            hits = [
                [extra[u], extra[v]]
                for u, v in combinations(T, 2)
                if gcd(q, int(A[j, u]), int(A[j, v])) == 1
            ]
            assert hits
            bills.append([int(J[j]), q, hits])
        prices.append([[extra[t] for t in T], bills])
    M = [{a for a, _, _ in bill} for _, bill in prices]
    usage = Counter(t for S in M for t in S)
    bundles = []
    for r in range(1, len(W) + 1):
        active = []
        for kk in combinations(range(len(W)), r):
            failed = set.intersection(*(M[k] for k in kk))
            union = set.union(*(set(W[k]) for k in kk))
            active.append((len(failed), len(union), kk))
        bundles.append(
            [r, sorted(Counter((a, b) for a, b, _ in active).items()), min(active)]
        )
        if min(active)[0] == 0:
            break
    one_kit = panel["stock"][0]["parts"][0]["kit"]
    assert (
        len(one_kit) == 6
        and one[:, [extra.index(w) for w in one_kit]].any(axis=1).all()
    )
    return {
        "optimal": prices,
        "uses": sorted(usage.items()),
        "shelves": bundles,
        "six": one_kit,
    }
