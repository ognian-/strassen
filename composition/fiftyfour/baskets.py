"""Reproduce the LIII table and open disjoint windows at both degrees."""

import json
from collections import Counter
from itertools import combinations

from ..fiftythree._lottery import group
from ..fiftythree.lottery import assess
from ._window import fixed, market, mask, worst
from .common import old


def covers(A):
    B = {mask(r) for _, r in A}
    for k in range(1, 16):
        P = [
            p
            for p in combinations(range(15), k)
            if not any(w & q == q for q in [sum(1 << i for i in p)] for w in B)
        ]
        if P:
            return [k, len(P), P]
    raise ValueError


def run(times, inputs):
    D = market(inputs)
    assert len(D) == 112
    historical = assess([r for r in D if r[1] < 5232])
    assert json.loads(json.dumps(historical)) == old("lottery")
    A, M = group(D)
    tests = []
    for low, high in (
        (3952, 4336),
        (4336, 4592),
        (4592, 5232),
        (5232, 5744),
        (3952, 5744),
    ):
        B = [r for r in A if low <= r[0][1] < high]
        H = [r for r in M if low <= r[0][1] < high]
        trials = []
        for name, S, W in fixed():
            trials.append([name, worst(B, S, W), worst(H, S, W)])
        tests.append([low, high, trials, covers(B)])
    new = []
    for d, k, _ in D:
        T = [(a[-1], mask(row)) for a, row in A if a[:2] == (d, k)]
        C = Counter(a for _, a in T)
        assert len(T) == 512
        new.append([d, k, sorted(C.items()), [a for _, a in T]])
    return {"historical": True, "tests": tests, "windows": new}
