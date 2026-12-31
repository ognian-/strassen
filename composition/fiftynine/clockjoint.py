"""Prices of preserving the same joint schedules with an unannounced failure."""

import numpy as np

from . import together as C
from .retune import set_up


def masks():
    X, L, R = set_up()
    w = [0, 0, 0, 2, 4, 4, 1, 0]
    W = np.tile(w, (9, 1))
    W[range(1, 9), range(8)] = 0
    Y = W @ X.T
    results = []
    extra = set()
    for i in [0, 4, 5, 6, 7]:
        for j in [0, 4, 5, 6, 7]:
            H = (Y[i][L] != Y[j][R]) @ (1 << np.arange(30))
            bad = H >= 0
            for m in C.masks():
                bad &= (H & m) != m
            if not bad.any():
                continue
            u, ii = np.unique(H[bad], return_index=True)
            indices = np.flatnonzero(bad)[ii]
            rows = {int(t): int(k) for t, k in zip(u, indices, strict=True)}
            if extra:
                assert set(rows) == extra
            extra = set(rows)
            results.append([i, j, [[k, rows[k]] for k in sorted(rows)]])
    assert len(extra) == 8 and {(i, j) for i, j, x in results} == {
        (0, 4),
        (4, 0),
        (5, 0),
        (5, 4),
        (5, 6),
    }
    missing = [[j + 1 for j in range(30) if not t >> j & 1] for t in sorted(extra)]
    for record in missing:
        a, b = [t for t in record if t % 15]
        assert 15 in record and 30 in record and a % 2 == b % 2 and a % 3 and b % 3
    return {"masks": sorted(extra), "zeros": missing, "receipts": results}


def bill(M, ticks):
    return [sum((m >> ((t - 1) % 30)) & 1 for t in ticks) for m in M]


def witness(h, goal, ticks, extra):
    z = 2 * h // 3
    counts = C.costs(h, goal, z)
    i, j, l, d, x = counts
    plan = [-1 if t in ticks else 0 for t in range(1, 6 * h - 2)]

    def add(code, n, kinds):
        free = [t for t, c in enumerate(plan, 1) if not c and C.kind(t) in kinds]
        assert len(free) >= n
        for t in free[:n]:
            plan[t - 1] = code

    add(1, x, "A")
    add(1, i - x, "U")
    add(2, j, "U")
    add(3, l, "Q")
    add(7, d, "UQ")
    verify = C.verify(h, goal, plan, z, True)
    check = bill(extra, ticks)
    assert min(check) < h
    return {
        "h": h,
        "goal": goal,
        "knot": ticks,
        "calendar": plan,
        "check": verify,
        "hidden": check,
    }


def run(times, inputs):
    result = masks()
    extra = result["masks"]
    result["point"] = witness(4, "point", [1, 2, 6, 11, 12, 15], extra)
    result["both"] = witness(7, "both", [1, 2, 3, 6, 9, 11, 12, 22, 30, 32], extra)
    trials = 0
    for h in range(2, 31):
        for goal, l in C.limits(h).items():
            for z in range(l, 2 * h // 3 + 1):
                plan = C.build(h, goal, z)
                C.verify(h, goal, plan, z)
                ticks = [t for t, c in enumerate(plan, 1) if c == -1]
                assert min(bill(extra, ticks)) >= h
                trials += 1
    result["checked"] = trials
    return result
