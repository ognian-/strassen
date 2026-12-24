"""Vary the return site and put a price on each distinct nonoriginal inventory."""

from collections import Counter, deque
from itertools import product

from ..fortyeight.links import links
from .common import old, past


def analyze(G, orig, seed, x, y):
    # The registered forward crossing is an additional service. Check
    # native graph membership independently from the counterfactual.
    terminals = orig - seed
    free = {u[1] for u in orig}
    kinds = sorted({u[1] for u in G} - free)
    assert len(kinds) == 2 and y[1] in kinds and x[1] in free
    sites = sorted(set(G) - terminals - {y})

    def distances(D, starts, reverse=False):
        graph = {v: set() for v in D}
        for v in D:
            if v not in terminals:
                for w in D[v]:
                    if reverse:
                        graph[w].add(v)
                    else:
                        graph[v].add(w)
        Q = deque(starts)
        dist = dict.fromkeys(starts, 0)
        while Q:
            v = Q.popleft()
            for u in graph[v]:
                if u not in dist:
                    Q.append(u)
                    dist[u] = dist[v] + 1
        return dist

    costs = {}
    for enable, k in product([True, False], [1, 2]):
        stock = free | ({y[1]} if k == 1 else set(kinds))
        D = {v: {u for u in G[v] if u[1] in stock} for v in G if v[1] in stock}
        # Only the single designated forward service can earn receipt one.
        D[y].discard(x)
        if enable:
            D[y].add(x)
        pre = distances(D, seed)[x] + 1
        to = distances(D, [y])
        back = distances(D, terminals, True)
        costs[enable, k] = {
            u: pre + to[u] + back[u] for u in sites if u in to and u in back
        }
    groups = Counter()
    log = []
    from fractions import Fraction as F

    for v in sites:
        A, B, C, D = [costs[j, k].get(v) for j, k in product([True, False], [1, 2])]
        cuts = sorted(
            {
                0,
                *[
                    a - b
                    for a in (A, C)
                    for b in (B, D)
                    if a is not None and b is not None and a > b
                ],
            }
        )
        assert all(g is None or h is not None and h <= g for h, g in ((A, C), (B, D)))
        if B is None:
            groups["no delivery"] += 1
            continue

        def bill(a, b, f):
            return min(
                (z + i * f for i, z in enumerate([a, b], 1) if z is not None),
                default=float("inf"),
            )

        votes = []
        for i, k in enumerate(cuts):
            r = F(k + cuts[i + 1], 2) if i + 1 < len(cuts) else k + 1
            votes.extend(bill(A, B, t) < bill(C, D, t) for t in (k, r))
        key = "all" if all(votes) else "none" if not any(votes) else "changes"
        groups[key] += 1
        if key != "none":
            log.append([v, [A, B, C, D], cuts, votes])
    z = next(r for r in log if r[0] == x)
    return {
        "native": [y in G[x], x in G[y]],
        "edge": [x, y],
        "counts": groups,
        "base": z[1],
        "strict": log,
    }


def run(times, inputs):
    log = []

    def visit(orig, seed, G, mode):
        if orig and orig != seed:
            rows = past(50, "links")[len(log)][1][1]
            _, _, x, y, *_ = rows[0][-1][0]
            x, y = [(t[0], tuple(t[1]), t[2]) for t in (x, y)]
            r = analyze(G, orig, seed, x, y)
            _, a, b = old("receipts")[len(log)][1][0]
            assert [a[0], b[0]] == r["base"][1::2]
            log.append(r)

    links.run(times, inputs, visit)
    return log
