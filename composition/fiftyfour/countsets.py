"""All fixed survey stocks and mask antichains, with LIII as a fresh control."""

import json
from collections import Counter
from itertools import combinations

from ..fiftythree.countcodes import run_cases
from ..fiftytwo.witness import domain
from ._counts import FULL, effects, least, losses, options, small, subs, table
from .common import old


def run(times, inputs):
    K, E, A, h, size = table()
    C = Counter(A[u][v] for u, v in combinations(range(1024), 2))
    T = {
        (u, v): A[u][v]
        for u, v in combinations(range(1024), 2)
        if domain(u | v) != 31 and A[u][v]
    }
    repeat = run_cases((K, E, T))
    assert json.loads(json.dumps(repeat)) == old("countcodes")
    assert len(C) == 46 and 0 not in C
    populations = []
    for k, clip in [(1, True), (1, False), (2, False), (3, False)]:
        cases = []
        for X in range(1024):
            Q = options(X, k, clip)
            use = least(small(), Q)
            if use:
                R = FULL
                for u in use:
                    R &= ~Q[u]
                assert not R
                cases.append([X, use, [u for u, v in Q.items() if v == FULL]])
        minimal = [
            X
            for X, _, _ in cases
            if not any(X != Y and X & Y == Y for Y, _, _ in cases)
        ]
        best = max(
            (m.bit_count(), X, u)
            for X in [1023]
            for u, m in options(X, k, clip).items()
        )
        missing = FULL
        for m in options(1023, k, clip).values():
            missing &= ~m
        populations.append(
            {
                "k": k,
                "clip": clip,
                "full": [best, missing],
                "minimal": minimal,
                "cases": cases,
            }
        )
    W = effects()
    late = []
    for D in losses(2):
        X = 1023 ^ D
        need = FULL
        for v in subs(X):
            need &= ~W[v][X]
        late.append([D, need, [E[i] for i in range(len(E)) if need >> i & 1]])
    return {
        "signatures": sorted(C.items()),
        "input": [K, size, E],
        "obligations": [E[i] for i in h],
        "controls": repeat,
        "late": late,
        "stocks": populations,
    }
