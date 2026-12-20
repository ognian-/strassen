"""Post hoc. A protected return across the live-cap pricing traces."""

from collections import defaultdict
from ..twentyfive.compiler import reorder
from .steering import spill, blocks, make
from .common import get, XXV


def run(times, inputs):
    panel = get("compiler", XXV)
    costs = get("steering", inputs)["prices"]
    lib = list(blocks())
    buckets = defaultdict(list)
    traces = []
    for pos, *_ in get("order"):
        r = panel["records"][pos]
        plan, _ = make(lib, r)
        later = []
        for i, t in enumerate([plan, reorder(plan, False), reorder(plan, True)]):
            a = spill(t, 17)[0]
            assert a == costs[pos][i]
            b = spill(t, 16)[0]
            assert b >= a
            later.append(b)
            buckets[r[0], r[6]].append((pos, i, a, b))
        traces.append([pos, later])
    results = []
    for (m, n), rows in sorted(buckets.items()):
        best = min(v[2] for v in rows)
        prev = min(v for v in rows if v[2] == best)

        def price(v, h):
            return v[2] + (h - 1) * v[3]

        lower = [min(price(v, h) for v in rows) for h in range(18, 25)]

        def loss(v):
            return [price(v, h) - b for h, b in enumerate(lower, 18)]

        chosen = min(rows, key=lambda v: (max(loss(v)), sum(loss(v)), v))
        rec = [
            m,
            n,
            best,
            prev,
            loss(prev),
            chosen,
            loss(chosen),
            lower,
            sum(max(loss(v)) == 0 for v in rows),
        ]
        plan, _ = make(lib, panel["records"][chosen[0]])
        s = [plan, reorder(plan, False), reorder(plan, True)][chosen[1]]
        results.append([*rec, spill(s, 16, True)[1]])
    return dict(traces=traces, decisions=results)
