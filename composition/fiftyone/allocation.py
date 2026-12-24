"""Transport counts between ternary children. Check every allocation on physical starts."""

from collections import Counter

from ..rival_pilot import delayed_colors, horizon, visits


def buckets(v, q):
    return [
        tuple([x for x in range(i, len(v), q) if v[x] == k] for k in (1, 2, 3))
        for i in range(q)
    ]


def bound(v):
    c = Counter(v)
    return min(c[1] + c[3], c[2] + c[3], (len(v) - c[0]) // 2)


def solve(v, e, independent=False):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix

    q = 3**e
    cells = buckets(v, q)
    ub = []
    for a, b, c in cells:
        ub.extend((len(a + c), len(b + c), len(a + b + c)))
    n = 3 * q
    rows = []
    cols = []
    coeff = []
    arcs = []
    for i in range(q):
        for r in [e - 1] if independent else range(e):
            for d in (-1, 1):
                j = (i + d * 3**r) % q
                for l in (3 * i, 3 * j + 1, 3 * i + 2, 3 * j + 2, n + r):
                    cols.append(len(arcs))
                    rows.append(l)
                    coeff.append(1)
                arcs.append((i, j, r))
    if not independent:
        for r in range(e):
            rows.append(n + r)
            cols.append(len(arcs))
            coeff.append(-1)
    cost = [-1] * len(arcs) if independent else [0] * len(arcs) + [-1]
    floor = bound(v) // e
    lim = [np.inf] * len(arcs) + ([] if independent else [floor])
    A = coo_matrix((coeff, (rows, cols)), shape=(n + e, len(cost)))
    sol = milp(
        cost,
        options={"mip_rel_gap": 0.0},
        integrality=1,
        bounds=Bounds(0, lim),
        constraints=LinearConstraint(A, [-np.inf] * n + [0] * e, ub + [np.inf] * e),
    )
    assert sol.success
    flow = [(*a, round(x)) for a, x in zip(arcs, sol.x) if x > 0.5]
    used = set()
    layers = Counter()
    for i, j, r, t in flow:
        assert t > 0 and (i - j) % 3**r == 0 and (i - j) % 3 ** (r + 1)
        for _ in range(t):
            x = (cells[i][0] or cells[i][2]).pop()
            y = (cells[j][1] or cells[j][2]).pop()
            assert v[x] & 1 and v[y] & 2 and x != y and x not in used and y not in used
            used.update([x, y])
            layers[r] += 1
    if independent:
        # Removing the parent restriction gives a separate bound at each parent.
        m = q // 3
        high = sum(
            min(
                bound(v[i::m]),
                sum(bool(x) for x in v[i::m])
                - max(sum(bool(x) for x in v[i + j * m :: q]) for j in range(3)),
            )
            for i in range(m)
        )
        return [layers[e - 1], high]
    return floor, [layers[r] for r in range(e)], flow


def run(times, inputs):
    log = []
    for t in (8, 9, 10):
        for s in (-1, 1, 0):
            v = visits(t, s, [horizon(t)])[horizon(t)] if s else delayed_colors(t, 3, 4)
            e = 4
            profile = []
            for j in range(1, t + 1):
                g = buckets(v, 3**j)
                profile.append(
                    [
                        min(len(a + c) for a, b, c in g),
                        min(len(b + c) for a, b, c in g),
                        min(
                            min(len(a + c), len(b + c), len(a + b + c) // 2)
                            for a, b, c in g
                        ),
                    ]
                )
            R = solve(v, e)
            log.append(
                {
                    "sign": s,
                    "t": t,
                    "counts": sorted(Counter(v).items()),
                    "cells": profile,
                    "joint": R,
                    "individual": [solve(v, j, True) for j in range(1, e + 1)],
                }
            )
    return log
