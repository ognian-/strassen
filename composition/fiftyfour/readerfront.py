"""Nondominated deadlines, worst bills and total bills on a common workload."""

import json
from collections import Counter


def joint(rows, kind, common):
    reps = {}
    for j, (mask, stop, n, pad, W, T, *_) in enumerate(rows):
        if (kind == 2 or kind == stop) and pad == int(n == 5 and common):
            reps.setdefault((n, W, T), j)
    return [
        [*x, reps[x]]
        for x in sorted(reps)
        if not any(x != y and all(i >= k for i, k in zip(x, y)) for y in reps)
    ]


def run(times, inputs):
    log = []
    hist = Counter()
    for i, (h, k, w, c, rows) in enumerate(
        json.loads((inputs / "readers.json").read_text())
    ):
        cases = []
        for kind in (0, 1, 2):
            for common in (False, True):
                P = joint(rows, kind, common)
                if not P:
                    continue
                old = [q[2] for q in P if q[0] == 5]
                later = [q[2] for q in P if q[0] == 6]
                if common:
                    assert all(q[1] > P[0][1] for q in P if q[0] == 6)
                gain = min(old) - min(later) if later else 0
                hist[c, kind, common, bool(later), gain > 0] += 1
                cases.append([kind, common, P, gain])
        log.append([i, h, k, w, c, cases])
    return {"fronts": log, "summary": [[*k, v] for k, v in sorted(hist.items())]}
