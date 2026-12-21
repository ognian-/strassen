"""Preserve nonstale pops and minimum predecessors in the closure search."""

from heapq import heappop, heappush
from time import perf_counter

from .. import planar_pilot as planar
from ..retention_pilot import distances
from ..twentysix.probes import flow, minimal
from .common import XXVI, get


def trace(start, g, graph, h, sign=1):
    queue = [(h[start], 0, sign * start)]
    seen = {start: 0}
    prev = {start: []}
    visits = []
    while queue:
        _, d, u = heappop(queue)
        u *= sign
        if seen[u] != d:
            continue
        visits.append(u)
        if u == g:
            q = [g]
            anc = {g}
            for v in q:
                for w in prev[v]:
                    if w not in anc:
                        q.append(w)
                        anc.add(w)
            return d, visits, {v: sorted(prev[v]) for v in q}
        for v in graph[u]:
            if seen.get(v, len(graph)) > d + 1:
                seen[v] = d + 1
                heappush(queue, (d + 1 + h[v], d + 1, sign * v))
                prev[v] = []
            if seen[v] == d + 1:
                prev[v].append(u)
    raise AssertionError


def certificate(req, cost, left):
    # Branch on precisely those remaining rows for which a bipartite
    # edge cover argument would be invalid.
    def odd(m):
        return m.bit_count() > 1 and (
            m.bit_count() != 2
            or ((m.bit_length() - 1 in left) == ((m & -m).bit_length() - 1 in left))
        )

    def search(rows, add):
        row = next((m for m in rows if odd(m)), 0)
        if not row:
            v = flow(rows, cost, left)
            bill = v["bill"] + sum(cost[j] for j in add)
            return bill, sorted(add + v["panel"]), 1
        choices = [
            search([x for x in rows if not x >> j & 1], add + [j])
            for j in range(len(cost))
            if row >> j & 1
        ]
        bill, panel, _ = min(choices)
        return bill, panel, sum(x[-1] for x in choices)

    if not any(map(odd, req)):
        return flow(req, cost, left)
    bill, panel, leaves = search(req, [])
    assert all(any(m >> j & 1 for j in panel) for m in req)
    return dict(bill=bill, panel=panel, leaves=leaves)


def run(times, inputs):
    z = get("probes", XXVI)
    old = get("search", XXVI)["paid"]
    rows = planar.loop_rows(6)
    n = len(rows)
    left = {i for i in range(n) if rows[0][i] % 2 == 0}
    out = {}
    sets = set()
    keys = set()

    def solve(ms):
        req = minimal(ms)
        return dict(
            total=len(ms),
            minimal=req,
            unit=certificate(req, [1] * n, left),
            priced=certificate(req, z["costs"], left),
        )

    for name, pairs in planar.edges(6).items():
        t = perf_counter()
        b = [max(abs(c[i] - c[j]) for i, j in pairs) for c in zip(*rows)]
        graph = [[] for _ in rows]
        for x, y in sorted(pairs):
            graph[x].append(y)
            graph[y].append(x)
        dist = [distances(graph, x) for x in range(n)]
        spec = []
        allreq = set()
        popreq = set()
        for g in range(n):
            offers = [
                [
                    (abs(a - c) + d - 1) // d if d else 0
                    for a, c, d in zip(r, rows[g], b)
                ]
                for r in rows
            ]
            h = list(map(max, offers))
            spec.append((offers, h))
            for u in dist[g]:
                if u == g:
                    continue
                threshold = max(
                    (
                        D - dist[u][s]
                        for s, D in dist[g].items()
                        if s != g and (D >= dist[u][s]) and D - dist[u][s] < h[u]
                    ),
                    default=-1,
                )
                if threshold >= 0:
                    popreq.add(
                        sum(1 << j for j, x in enumerate(offers[u]) if x > threshold)
                    )
                if h[u]:
                    allreq.add(
                        sum(1 << j for j, x in enumerate(offers[u]) if x == h[u])
                    )
        sets.update(popreq)
        keys.update(allreq)
        a = solve(popreq)
        c = solve(allreq)
        times[name + "_selection"] = perf_counter() - t
        t = perf_counter()
        totals = [0] * 6
        for g, (offers, h) in enumerate(spec):
            hp = [max([0] + [v[j] for j in a["priced"]["panel"]]) for v in offers]
            hc = [max([0] + [v[j] for j in c["priced"]["panel"]]) for v in offers]
            assert all(hc[u] == h[u] for u in dist[g])
            for s, D in dist[g].items():
                if s == g:
                    continue
                d, path, pred = trace(s, g, graph, h)
                e, q, r = trace(s, g, graph, hp)
                f, allq, w = trace(s, g, graph, [0] * n)
                assert D == d == e == f and set(q) == set(path) and pred == r == w
                expected = sorted(
                    (dist[s][v] + h[v], dist[s][v], v)
                    for v in dist[s]
                    if (dist[s][v] + h[v], dist[s][v], v) <= (D, D, g)
                )
                assert path == [x[2] for x in expected]
                for i, x in enumerate(
                    (
                        1,
                        D,
                        len(path),
                        len(allq),
                        q != path,
                        sum(map(len, pred.values())),
                    )
                ):
                    totals[i] += x
        assert totals[:4] == [
            old[name]["replay"][k] for k in ("tasks", "distance_sum", "all", "zero")
        ]
        times[name + "_replay"] = perf_counter() - t
        out[name] = dict(
            pops=a, keyed=c, totals=totals, prior=z["sectors"][name]["priced"]["bill"]
        )
    out["joint"] = dict(pops=solve(sets), keyed=solve(keys))
    t = perf_counter()
    for model in ("unit", "priced"):
        panel = out["joint"]["pops"][model]["panel"]
        lost = []
        trials = 0
        order = [0, 0]
        for name, pairs in planar.edges(6).items():
            b = [max(abs(c[i] - c[j]) for i, j in pairs) for c in zip(*rows)]
            graph = [[] for _ in rows]
            for x, y in sorted(pairs):
                graph[x].append(y)
                graph[y].append(x)
            for g in range(n):
                offers = [
                    [
                        (abs(a - c) + d - 1) // d if d else 0
                        for a, c, d in zip(r, rows[g], b)
                    ]
                    for r in rows
                ]
                h = list(map(max, offers))
                hp = [max(v[j] for j in panel) for v in offers]
                component = distances(graph, g)
                lost.extend(
                    [name, g, u, h[u], hp[u]] for u in component if h[u] != hp[u]
                )
                for s in component:
                    if s != g:
                        for i, sign in enumerate([1, -1]):
                            a, order1, u = trace(s, g, graph, h, sign)
                            d2, v, w = trace(s, g, graph, hp, sign)
                            assert a == d2 and set(order1) == set(v) and u == w
                            order[i] += order1 != v
                        trials += 1
        out["joint"][model] = [lost, trials, order]
    times["joint_replay"] = perf_counter() - t
    return out
