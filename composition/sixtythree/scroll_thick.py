"""Upper bounds for every shared deletion on coordinate thickenings."""

from collections import Counter

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order, maximum_flow

from ..sixtyone.traces import dim, terms
from ._write import emit


def cut(d, v, order, separate):
    b = np.array([np.roll([16, -8, 4, -2, 1], i) for i in range(5)])
    full = np.asarray([u for h in range(3) for u in terms(d - h)])
    x = full[(full @ b + np.asarray(v) >= 0).all(1)]
    y = x
    h = d - y.sum(1)
    rank = 10 * (dim(d) + dim(d - 1)) - 35 * d - 503
    values = []
    parents = []
    for i in range(5):
        for a in range(order + 1):
            for c in range(order + 1 - a):
                for mode in [0, 1] if separate else [2]:
                    sel = (y[:, i] == a) & (y[:, i - 2] == c)
                    if mode != 2:
                        sel &= (h == mode) | (h == 2)
                    values.append(np.flatnonzero(sel))
                    parents.append((i, a, c, mode))
    layers = {label: j for j, label in enumerate(parents)}
    m = len(layers)
    cap = 30 if separate else 60
    sink = m + len(y) + 1
    arcs = []
    for j, (i, a, c, mode) in enumerate(parents):
        arcs.append((0, j + 1, cap))
        arcs.extend((j + 1, m + 1 + k, 10**6) for k in values[j])
        for da, dc in [(a - 1, c), (a, c - 1)]:
            p = layers.get((i, da, dc, mode))
            if p is not None:
                arcs.append((j + 1, p + 1, 10**6))
    arcs.extend((m + 1 + k, sink, 1) for k in range(len(y)))
    tails, heads, weights = zip(*arcs, strict=True)
    graph = csr_matrix(
        (weights, (tails, heads)), shape=(sink + 1, sink + 1), dtype=np.int32
    )
    flow = maximum_flow(graph, 0, sink)
    residual = graph - flow.flow
    residual.eliminate_zeros()
    balance = np.asarray(flow.flow.sum(axis=1)).ravel()
    assert balance[0] == -balance[-1] == flow.flow_value
    assert not balance[1:-1].any() and residual.min() >= 0
    assert (flow.flow + flow.flow.T).nnz == 0
    src = set(breadth_first_order(residual, 0, return_predecessors=False))
    chosen = [j for j in range(m) if j + 1 in src]
    overlap = Counter(int(k) for j in chosen for k in values[j])
    gain = cap * len(chosen) - len(overlap)
    assert gain == cap * m - int(flow.flow_value)
    return {
        "d": d,
        "v": list(v),
        "order": order,
        "split": separate,
        "before": len(y) - rank,
        "gain": gain,
        "after": len(y) - rank + gain,
        "bought": [parents[j] for j in chosen],
        "distinct": len(overlap),
        "raw": sum(overlap.values()),
    }


def run():
    results = [
        cut(d, v, ordr, split)
        for d, v in [
            (d, tuple((358 - 11 * d + 4 - i) // 5 for i in range(5)))
            for d in range(17, 21)
        ]
        + [(18, (31, 31, 34, 31, 34))]
        for ordr in (5,)
        for split in (True,)
    ]
    assert [r["after"] for r in results[:4]] == [-23, -27, -88, -215]
    return results


if __name__ == "__main__":
    emit(run)
