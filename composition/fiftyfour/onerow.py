"""Independent Bellman proof of the exceptional one-write gains. No large census needed."""

from collections import Counter

import numpy as np

from ._writecost import junction, placement, terminal
from .selective import obligations, selective

C = (0, 0, 0)


def negative(G, work):
    n = len(G)
    upper = G.max(1)[::-1].cumsum(0)[::-1]

    def visit(i, value):
        work[i] += 1
        H = value + G[i]
        if i + 1 == n:
            for j in np.flatnonzero(H.min(axis=1) > 0):
                yield (int(j),)
            return
        ok = (H + upper[i + 1]).min(axis=1) > 0
        for j in np.flatnonzero(ok):
            for t in visit(i + 1, H[j]):
                yield (int(j), *t)

    if upper[0].min() > 0:
        yield from visit(0, np.zeros(G.shape[-1], dtype=int))


def run(times, inputs):
    data, act = selective(C)
    Z = placement(C)
    pos = list(data).index(15)
    jump = junction(3)[1]
    F = [terminal(data, Z, x) for x in range(len(jump))]
    work = Counter()
    improved = {}
    for x, a, y, P, U, V in obligations(C):
        for z in range(len(Z)):
            G = np.array(
                [
                    v - w[:, z, None] - t[:, None]
                    for v, w, t in zip(U, V, P, strict=True)
                ]
            )
            for p in negative(G, work):
                diff = int(G[np.arange(len(data)), p].sum(0).min())
                assert diff == 1
                improved.setdefault((x, p), []).append([a, y, z])
    assert len(improved) == 24

    def static(x, p):
        return int(sum(v[j] for v, j in zip(F[x], p, strict=True)).min())

    def price(x, p):
        return static(x, p) - int((x, p) in improved)

    # A discounted potential can only introduce new violations entering
    # a discounted state. Check all incident moves by reversibility.
    comparisons = 0
    rows = []
    for (x, p), moves in sorted(improved.items()):
        r = price(x, p)
        for j, ((d, t), i) in enumerate(zip(data.values(), p, strict=True)):
            for k in range(len(Z)):
                q = (*p[:j], k, *p[j + 1 :])
                assert price(x, q) <= r + d[x, i, k]
                comparisons += 1
        for a, y in enumerate(jump[x]):
            q = list(p)
            q[pos] = int(act[x, a, p[pos]])
            bill = sum(
                int(t[x, a, i]) for (d, t), i in zip(data.values(), p, strict=True)
            )
            assert price(int(y), tuple(q)) <= r + bill
            comparisons += 1
        rows.append([x, list(p), r, moves])
    return {
        "branches": sorted(work.items()),
        "incident": comparisons,
        "exceptions": rows,
    }
