"""Construct a rectangle for which both eager orders lose to deferral."""

import json

from .shapes import HOSTS, best, check, early, indices, restrict, size


def normalize(sh, record):
    t = HOSTS[sh]
    for i, k in ((1, "inner"), (2, "column")):
        _, t = restrict(sh, t, i, tuple(record[k]), True)
        check(sh, t)
    return t


def stack(rows):
    # Shape (2,3,4) at each block. Stack A and the output, sharing B.
    n = 2 * len(rows)
    return tuple(
        sorted(
            (
                u << (6 * r),
                v,
                sum(1 << ((i // 2) * n + 2 * r + i % 2) for i in indices(w)),
            )
            for r, t in enumerate(rows)
            for u, v, w in t
        )
    )


def prices(sh, t):
    check(sh, t)
    a, u = restrict(sh, t, 1, (4, 4))
    b, v = restrict(sh, t, 2, (8, 8))
    c, w = restrict(a, u, 2, (8, 8))
    assert (c, w) == restrict(b, v, 1, (4, 4))
    A = early(a, u, 2, (8, 8))
    B = early(b, v, 1, (4, 4))
    W = best(w)
    for r in W:
        check(c, r)
    return [[size(G) for G in (A, B, W)], min(W), [len(t), len(w), len(W)]]


def run(times, inputs):
    sh = (2, 3, 4)
    examples = next(
        r["examples"]
        for k, r in json.loads((inputs / "shapes.json").read_text())
        if tuple(k) == sh
    )
    out = []
    for pair in (((13, 12), (11, 12)), ((16, 14), (12, 14))):
        records = [
            next(
                q
                for q in examples
                if (q["inner_first"][-1], q["column_first"][-1]) == cost
            )
            for cost in pair
        ]
        blocks = [normalize(sh, q) for q in records]
        parent = stack(blocks)
        costs = [prices(sh, t)[0] for t in blocks]
        p = prices((4, 3, 4), parent)
        assert p[0] == list(map(sum, zip(*costs)))
        assert min(p[0][:2]) > p[0][2]
        out.append([records, parent, costs, p])
        best.cache_clear()
    return out
