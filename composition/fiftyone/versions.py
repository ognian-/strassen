"""Exchange acquisitions sharing one recurrence key. Keep the whole record."""

from itertools import combinations

from ..fortyfive.versions import one
from ..fortynine.versions import old, one_case


def run(times, inputs):
    log = []
    for i, q in enumerate(old("comparisons")["runs"]):
        script = q["script"]
        indexes = [0, 1, 2, 3, 4, 7, 5, 6]
        changes = [script[k] for k in indexes]
        ref = q["rows"][8:16]
        seen = {}
        control = []
        for k in indexes:
            row = ref[k][:]
            label = k if row[3] < 0 else row[3]
            row[3] = seen.get(label, -1)
            seen.setdefault(label, len(control))
            control.append(row)
        keys = [j if t[3] < 0 else t[3] for j, t in enumerate(control)]
        a, b, c, R = one((i, 1, 3, changes, control, 3))
        pairs = [(u, v) for u, v in combinations(range(8), 2) if keys[u] == keys[v]]
        done = set()
        from itertools import product

        for (u, v), (x, y) in product(pairs, repeat=2):
            order = list(range(8))
            order[u], order[v] = order[v], order[u]
            order[x], order[y] = order[y], order[x]
            if tuple(order) in done:
                continue
            done.add(tuple(order))
            W = [R[j] for j in order]
            assert all(a0[0] == b0[0] for a0, b0 in zip(W, R))
            vals = one_case(None, prepared=(a, b, c, W))[-1]

            def best(H, cap):
                p = min(cost for w, cost, d, _ in H if d and w <= cap)
                return [
                    p,
                    sorted({d for w, cost, d, _ in H if d and w <= cap and cost == p}),
                ]

            log.append([i, order, keys, [best(H, cap) for cap in (3, 4) for H in vals]])
    return log
