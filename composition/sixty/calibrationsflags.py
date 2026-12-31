"""Whole-graph degree savings and growth certificates on the seven directions."""

import argparse
import json
from itertools import product
from math import prod
from pathlib import Path

import numpy as np

from ..fiftyeight.calibrations_algebra import AX, GOALS, READINGS, place, simplex
from ..fortyseven.common import past


def volume(flag):
    S = simplex()
    values = []
    for cost, w in [(3, READINGS[g]) for g in GOALS] + [(1, t) for t in flag]:
        S = place(S, np.array([w.count(a) * (6 // cost) for a in AX], dtype=np.int64))
        values.append(int(S[2].sum()))
    return values


def run():
    old = past(55, "coflags")["cubic"]["degree15"]
    R = []
    folded = past(57, "calibrations_flags")
    removed = set(folded["old_omissions"] + [folded["flag"], 34])
    for i, (f, g) in enumerate(old):
        cap = 6**7 * prod(min(len(w), 3) for w in f)
        V = volume(f)
        W = V if f == g else volume(g)
        assert sorted(map(len, f)) == sorted(map(len, g))
        assert max(V + W) <= 6**7 * 81
        if max(V + W) > cap:
            removed.add(i)
        R.append([i, cap, V, W])
    assert len(removed) == 14
    powers = []
    for beta in (1, 2, 4):  # slowdown times four
        for k in (1, 2, 3):
            values = [8 - k * beta, 4, 4 * k - 8]
            powers.append([beta, k, *values, max(values)])
    # e^i d^j u^l divides e^a d u^4 with i>=1, total degree 5.
    pole = []
    for a in (2, 1, 0):
        pole.append(
            [
                a,
                [
                    list(T)
                    for T in product(range(1, a + 1), range(2), range(5))
                    if sum(T) == 5
                ],
            ]
        )
    return {"charts": R, "removed": sorted(removed), "powers": powers, "poles": pole}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
