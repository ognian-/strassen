"""Do the six-mask late minima reach the period-thirty knot instruments?"""

import json
from collections import Counter

import numpy as np

from ._conceal import price
from .gaps import INFTY, loss
from .retune import set_up

REQUIRES = ("gaps", "holelaw")


def trial(w, X, L, R):
    P = X @ w
    Y = [P] + [P - a * v for a, v in zip(w, X.T, strict=True)]
    names = [0, *(j + 1 for j, t in enumerate(w) if t)]
    masks = {}
    hurt = {}
    late = []
    for i in names:
        for j in names:
            H = (Y[i][L] != Y[j][R]) @ (1 << np.arange(30))
            xs, idx = np.unique(H, return_index=True)
            for x, row in zip(xs, idx, strict=True):
                x = int(x)
                rec = (i, j, int(row))
                masks.setdefault(x, rec)
                k, d = loss(x)
                if k == INFTY:
                    continue
                key = tuple(sorted((i, j)))
                record = (k, d, x, *rec)
                if key not in hurt or record < hurt[key]:
                    hurt[key] = record
                if d > 30:
                    late.append(record)
    by = Counter(loss(h)[1] for h in masks)
    out = {
        "weight": w,
        "rivals": len(masks),
        "dates": sorted(by.items()),
        "late": min(late) if late else None,
        "changes": [],
        "last_edge": max((u[1] for u in hurt.values()), default=0),
    }
    for t in range(29):
        classes = price([[i, j, c] for (i, j), c in hurt.items() if c[0] <= t])
        f = len(classes) if classes else None
        if not out["changes"] or out["changes"][-1][1] != f:
            out["changes"].append((t, f))
    return out, hurt, set(masks)


def run(times, inputs):
    hist = json.loads((inputs / "gaps.json").read_text())
    X, L, R = set_up()
    fits = sorted({tuple(w) for r in hist for _, s, w, g in r["passes"]})
    bad = {}
    seen = set()
    results = []
    for w in fits:
        t, h, s = trial(w, X, L, R)
        results.append(t)
        bad[w] = h
        seen.update(s)
    for r in hist:
        for j, (d, s, w, B) in enumerate(r["passes"]):
            before = r["passes"][j + 1][0] if j + 1 < len(r["passes"]) else 29
            H = bad[tuple(w)]
            for group in B:
                for i in group:
                    for m in group:
                        u, v = sorted(
                            (
                                i if i == 0 or w[i - 1] else 0,
                                m if m == 0 or w[m - 1] else 0,
                            )
                        )
                        assert (u, v) not in H or H[u, v][0] >= before
    counts = Counter(loss(x) for x in seen)
    all_masks = {
        (k, n): count
        for k, n, count, *_ in json.loads((inputs / "holelaw.json").read_text())
    }
    assert all(n <= all_masks[key] for key, n in counts.items())
    return {"results": results, "seen": [[*k, x] for k, x in sorted(counts.items())]}
