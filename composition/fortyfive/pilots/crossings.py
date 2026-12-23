"""From the strassen root: PYTHONPATH=. python -B /path/to/crossings.py"""

import json
from pathlib import Path

from composition.fortyfour.compiler import c, pairs
from composition.thirtyfour.compiler import model


def test(t, old):
    ops, full, _, uses = model(t, 0)
    # Forward peak-legal graph. State is the set of unexecuted gates.
    layer = [{full: None}]
    live = {full: sum(u for u, v in uses.items() if not u & full and v & (full | 1))}
    while 0 not in layer[-1]:
        nxt = {}
        for m in layer[-1]:
            Y = []
            for i, deps in ops.items():
                if not m >> i & 1 or m & deps:
                    continue
                q = m ^ (1 << i)
                if q not in live:
                    mask = live[m] | (1 << i)
                    for b in (deps & -deps, 1 << (deps.bit_length() - 1)):
                        if not uses[b] & (q | 1):
                            mask &= ~b
                    live[q] = mask
                if live[q].bit_count() <= 17:
                    nxt[q] = None
                    Y.append(q)
            layer[-1][m] = Y
        assert nxt
        layer.append(nxt)
    sizes = [len(g) for g in layer]
    n = len(layer)
    for i in reversed(range(n - 1)):
        for m in list(layer[i]):
            z = [q for q in layer[i][m] if q in layer[i + 1]]
            if z:
                layer[i][m] = z
            else:
                del layer[i][m]
    assert all(
        live[m] == sum(u for u, v in uses.items() if not u & m and v & (m | 1))
        for g in layer
        for m in g
    )
    ans = []
    for cap, (_, control) in zip([14, 15], old):
        cost = {m: max(0, live[m].bit_count() - cap) for g in layer for m in g}
        # w[i,j] is a compatible minimum across just layers i,...,j-1.
        w = {}
        for j in range(1, n + 1):
            D = {m: cost[m] for m in layer[j - 1]}
            w[j - 1, j] = min(D.values())
            for i in reversed(range(j - 1)):
                D = {m: cost[m] + min(D[q] for q in layer[i][m]) for m in layer[i]}
                w[i, j] = min(D.values())
        assert w[0, n] == control[-1][2]
        bounds = []
        for k in range(1, n + 1):
            best = [(0, [])]
            for j in range(1, n + 1):
                best.append(
                    max(
                        (best[i][0] + w[i, j], best[i][1] + [[i, j, w[i, j]]])
                        for i in range(max(j - k, 0), j)
                    )
                )
            bill, z = best[-1]
            bounds.append(bill)
            if bill == w[0, n]:
                break
        assert sum(a[2] for a in z) == bill
        ans.append(dict(cap=cap, floor=bill, by_max_window=bounds, attaining=z))
    # Weighted path in the quotient. A different compatible representative
    # may be used for each step. These are lower bounds only.
    from collections import Counter

    counts = {}
    for m in live:
        if live[m].bit_count() > 17:
            continue
        row = Counter(
            min(3, (u & (m | 1)).bit_count()) for k, u in uses.items() if k & live[m]
        )
        counts[m] = row[1], row[2], row[3]
    unmarked = {
        m: tuple(
            min(3, (u & (m | 1)).bit_count()) for k, u in uses.items() if k & live[m]
        )
        for g in layer
        for m in g
    }

    def signature(key):
        groups = 0
        arcs = 0
        bills = {key(full): [1, 0]}
        for g in layer[:-1]:
            edges = set()
            target = {}
            groups += len(bills)
            for m, children in g.items():
                a = key(m)
                x, y = bills[a]
                for q in children:
                    b = key(q)
                    edges.add((a, b))
                    size = live[q].bit_count()
                    r, s = target.get(b, (999, 999))
                    target[b] = (
                        min(r, x + max(0, size - 14)),
                        min(s, y + max(0, size - 15)),
                    )
            arcs += len(edges)
            bills = target
        return [groups + 1, arcs, *bills[key(0)]]

    answer = [
        signature(key)
        for key in (
            lambda m: live[m].bit_count(),
            counts.get,
            unmarked.get,
            live.get,
            lambda m: m,
        )
    ]
    assert answer[-1][2:] == [p["floor"] for p in ans]
    assert all(a <= b for row in answer for a, b in zip(row[2:], answer[-1][2:]))
    # Also track two fixed stage flags common to both disjoint winners.
    stage = signature(lambda m: (counts[m], m >> 62 & 3))
    return dict(
        keys=answer,
        stage=stage,
        reachable=sizes,
        viable=[len(g) for g in layer],
        prices=ans,
    )


if __name__ == "__main__":
    prev = json.loads(Path("artifacts/campaign44/compiler.json").read_text())
    base = next(iter(c.schedules()))[2]
    rows = {}
    for i, (a, b, t) in enumerate(pairs(base)):
        if i not in (14, 142, 194):
            continue
        assert [a, b] == prev[i][:2]
        rows[i] = test(t, prev[i][-1])
    print(json.dumps(rows, indent=1))
