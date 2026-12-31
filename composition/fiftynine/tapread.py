"""Return the 148-tap solutions to two failures and to other response contracts."""

import json
from collections import Counter
from itertools import combinations

import numpy as np

from ._units import pack, population
from .shortmark import histories
from .tappairs import PAIRS
from .together import masks

REQUIRES = ("tappairs",)


def run(times, inputs):
    result = json.loads((inputs / "tappairs.json").read_text())
    points = population()
    P = pack(4097)
    X = np.array([[P[t] for t in p] for p in points], np.int64)
    L, R = histories(points)
    reports = []
    for w, count, answers in result["winners"]:
        per = {}
        base = X @ w
        after = [base - w[j] * X[:, j] for j in range(8)]
        records = {}
        for i, row in enumerate([base, *after]):
            for j, u in enumerate(row.tolist()):
                tag = records.setdefault(u, [j, []])
                assert tag[0] == j
                tag[1].append(i)
        assert len(records) == answers
        choices = Counter(len(s) for j, s in records.values())
        for i, j in combinations(range(8), 2):
            c = base - w[i] * X[:, i] - w[j] * X[:, j]
            dist = (c[L] != c[R]) @ (1 << np.arange(30))
            ok = np.logical_or.reduce([dist & m == m for m in masks()])
            bad = None
            if not ok.all():
                k = int(np.argmin(ok))
                bad = [k, int(dist[k])]
            per[i, j] = [len(set(c)), int(ok.sum()), bad]
        lost = []
        for i, j in PAIRS:
            v = [*w]
            v[i] = v[j] = 0
            c = X @ v
            y = next((k, t) for k, t in combinations(range(len(c)), 2) if c[k] == c[t])
            lost.append([i, j, *y])
        reports.append(
            {
                "weight": w,
                "messages": sorted(choices.items()),
                "all": [[*u, *z] for u, z in per.items()],
                "missing_total": lost,
            }
        )
    return reports
