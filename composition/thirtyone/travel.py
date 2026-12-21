"""Primary price plus worst replacement after one known loss."""

from functools import cache

from ..thirty.travel import earlier, p
from ..twentyeight.probes import certificate
from .common import old


def run(times, inputs):
    panel = earlier("probes")["joint"]["keyed"]
    graph = [set() for _ in range(132)]
    for edges in p.planar.edges(6).values():
        for i, j in edges:
            graph[i].add(j)
            graph[j].add(i)
    req = panel["minimal"]
    left = {i for i, x in enumerate(p.planar.loop_rows(6)[0]) if x % 2 == 0}
    out = []
    for tag, control in zip(("unit", "priced"), old("travel")):
        costs = [1] * 132 if tag == "unit" else p.get("probes", p.XXVI)["costs"]

        @cache
        def lower(forced):
            rows = [x for x in req if not x & forced] + [
                1 << i for i in range(132) if forced >> i & 1
            ]
            return certificate(rows, costs, left)

        P = lower(0)["bill"]
        assert P == control[1]
        best = P + control[2][0]
        record = [control[2][2], panel[tag]["panel"], control[2][-1]]
        counts = []
        for depot in range(132):
            dist = {depot: 0}
            q = [depot]
            for i in q:
                for j in sorted(graph[i]):
                    if j not in dist:
                        q.append(j)
                        dist[j] = dist[i] + 1
            fee = [dist.get(i, 10**6) + c for i, c in enumerate(costs)]
            lb = max(fee[m.bit_length() - 1] for m in req if m.bit_count() == 1)
            for cap in range(lb, best - P):
                if P + cap >= best:
                    break
                seen = set()
                cheap = sum(1 << j for j, t in enumerate(fee) if t <= cap)

                def visit(F):
                    nonlocal best, record
                    if F in seen:
                        return
                    seen.add(F)
                    sol = lower(F)
                    if sol["bill"] + cap >= best:
                        return
                    panel0 = sol["panel"]
                    mask = sum(1 << i for i in panel0)
                    assert mask & F == F
                    moves = []
                    for x in panel0:
                        unique = [m for m in req if (mask & m) == 1 << x]
                        if not unique:
                            continue
                        possible = cheap
                        branch = 0
                        for m in unique:
                            possible &= m
                            branch |= m & ~mask
                            if not possible:
                                break
                        if not possible:
                            # Keeping all these private clauses leaves no common
                            # spare. Even dropping x needs another purchased site.
                            while branch:
                                v = branch & -branch
                                branch -= v
                                visit(F | v)
                            return
                        moves.append(
                            min(
                                (t, dist[i], i, x)
                                for i, t in enumerate(fee)
                                if possible >> i & 1
                            )
                        )
                    best = sol["bill"] + max(r[0] for r in moves)
                    record = [depot, panel0, moves]

                visit(0)
                counts.append([depot, cap, len(seen)])
        depot, sites, moves = record
        assert best == sum(costs[i] for i in sites) + max(t for t, *_ in moves)
        for x in sites:
            available = set(sites) - {x}
            available.update(i for t, d, i, y in moves if y == x)
            assert all(any(m >> j & 1 for j in available) for m in req)
        out.append([tag, P, best, record, counts])
    return out
