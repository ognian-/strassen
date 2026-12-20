"""Shared observer tests, exact shortest predecessor sets and charged addresses."""

from collections import defaultdict
from heapq import heappop, heappush
from functools import cache
from time import perf_counter
from .. import retention_pilot as r
from .. import planar_pilot as p
from ..twentyfive.rotations import keys
from .exchange import ALPHABET, physical
from .common import get, XXIV


def shortest(graph, start, goals, h):
    heap = [(h[start], 0, start)]
    best = {start: 0}
    prev = defaultdict(set)
    pops = 0
    peak = 1
    end = 10**9
    dest = set()
    while heap:
        f, d, u = heappop(heap)
        if f > end:
            break
        if best[u] != d:
            continue
        pops += 1
        if u in goals:
            end = d
            dest.add(u)
            continue
        for v, w, a in graph[u]:
            t = d + w
            if t < best.get(v, 10**9):
                best[v] = t
                prev[v] = {(u, a)}
                heappush(heap, (t + h[v], t, v))
            elif t == best[v]:
                prev[v].add((u, a))
        peak = max(peak, len(heap))
    assert dest

    @cache
    def paths(v):
        if v == start:
            return [()]
        return [s + (a,) for u, a in sorted(prev[v]) for s in paths(u)]

    return [pops, peak, len(best)], end, sorted(s for v in dest for s in paths(v))


def benchmark(graph, obs, tasks, record):
    start = perf_counter()
    edges = [(u, v, w) for u, adj in enumerate(graph) for v, w, a in adj]
    cols = list(zip(*obs))
    # Directed bound on decreases. A free decrease forbids this coordinate.
    scale = []
    for col in cols:
        rates = [
            ((col[u] - col[v] + w - 1) // w if w else 10**9)
            for u, v, w in edges
            if col[u] > col[v]
        ]
        scale.append(max(rates, default=0))
    record["preprocess"] = perf_counter() - start
    record["bound"] = [0.0, 0.0, 0.0]
    record["search"] = [0.0, 0.0, 0.0]
    result = []
    for src, goals in tasks:
        work = []
        for i, k in enumerate([0, 1, len(cols)]):
            t = perf_counter()
            targets = [max(col[g] for g in goals) for col in cols[:k]]
            h = [
                max(
                    [0]
                    + [
                        (row[j] - a + scale[j] - 1) // scale[j]
                        for j, a in enumerate(targets)
                        if 0 < scale[j] < 10**9
                    ]
                )
                for row in obs
            ]
            record["bound"][i] += perf_counter() - t
            assert all(h[u] <= w + h[v] for u, v, w in edges)
            t = perf_counter()
            counts, d, words = shortest(graph, src, goals, h)
            record["search"][i] += perf_counter() - t
            if not i:
                truth = d, words
            assert truth == (d, words)
            work.append(counts)
        result.append([src, sorted(goals), d, words, work])
    return dict(
        vertices=len(graph),
        edges=len(edges),
        scale=scale,
        cells=len(graph) * len(scale),
        results=result,
    )


def exchange(tag, times):
    t = perf_counter()
    root, step, read = physical(tag)
    nodes = [root]
    ids = {root: 0}
    obs = [read(root)]
    edges = [[]]
    lo = 0
    for depth in range(1, 8):
        end = len(nodes)
        goals = set()
        for i in range(lo, end):
            for a in ALPHABET:
                x = step(nodes[i], a)
                if x not in ids:
                    ids[x] = len(nodes)
                    nodes.append(x)
                    obs.append(read(x))
                    edges.append([])
                j = ids[x]
                edges[i].append((j, 1, a))
                if sum(obs[j][:9]) != sum(obs[j][9:]):
                    goals.add(j)
        if goals:
            break
        lo = end
    assert goals
    times["build"] = perf_counter() - t
    return benchmark(edges, obs, [(0, goals)], times)


def rotation(face, mode, times):
    t = perf_counter()
    labels = [keys(path)[mode] for path in face["paths"]]
    universe = sorted(set.union(*labels))
    vertices = [(i, x) for i in range(8) for x in face["options"][i % 4]]
    graph = [
        [
            (v, len(labels[y] - labels[x]), y)
            for v, (j, y) in enumerate(vertices)
            if j == i + 1
        ]
        for i, x in vertices
    ]
    obs = [tuple(int(z not in labels[x]) for z in universe) for i, x in vertices]
    tasks = [
        (u, {v})
        for u, (i, x) in enumerate(vertices)
        if i < 4
        for v, (j, y) in enumerate(vertices)
        if i < j <= i + 4
    ]
    times["build"] = perf_counter() - t
    return benchmark(graph, obs, tasks, times)


def priced(timing):
    # Choose probes before timing any searches. Price a fresh trip from 0
    # to each probe in the shared graph, including one reading per trip.
    t = perf_counter()
    rows = p.loop_rows(6)
    sectors = p.edges(6)
    graph = [set() for _ in rows]
    for i, j in sectors["shared"]:
        graph[i].add(j)
        graph[j].add(i)
    costs = r.distances(graph, 0)
    out = {}
    for name, pairs in sectors.items():
        b = [max(abs(c[i] - c[j]) for i, j in pairs) for c in zip(*rows)]
        order = []
        for i in range(132):
            for j in range(i):
                w = [
                    (abs(a - c) + d - 1) // d if d else 0
                    for a, c, d in zip(rows[i], rows[j], b)
                ]
                m = max(w)
                order.append([k for k, x in enumerate(w) if x == m])
        masks = [0] * 132
        for i, choices in enumerate(order):
            for k in choices:
                masks[k] |= 1 << i
        need = (1 << len(order)) - 1
        chosen = []
        while need:
            k = max(
                range(132),
                key=lambda j: ((masks[j] & need).bit_count() / (1 + costs[j]), -j),
            )
            chosen.append(k)
            need &= ~masks[k]
        for j in chosen[::-1]:
            if all(any(k != j and k in chosen for k in u) for u in order):
                chosen.remove(j)
        assert all(any(k in chosen for k in u) for u in order)
        out[name] = dict(
            panel=chosen,
            bill=sum(1 + costs[j] for j in chosen),
            full=sum(costs.values()) + 132,
        )
    timing["selection"] = perf_counter() - t
    for name, pairs in sectors.items():
        a = out[name]
        t = perf_counter()
        v = r.benchmark(rows, pairs)
        timing[name] = perf_counter() - t
        a["replay"] = v
    assert sum(a["replay"]["tasks"] for a in out.values()) == 36802
    return out


def repairs():
    blocks = get("fold")["horizon"]["1"]["failed"]
    opts = get("dispatch", XXIV)["cells"]
    bits = [1 << i for i in range(9)]
    contexts = [(e, j) for e in [0, *bits] for j in range(len(opts))]
    histories = sorted(set().union(*blocks))
    bad = r.obstructions(
        histories, {(e, j): {x: opts[j][x | e] for x in histories} for e, j in contexts}
    )
    conflicts = list(bad)

    @cache
    def forbidden(mask):
        rows = set(x for i, b in enumerate(blocks) if mask >> i & 1 for x in b)
        return sum(1 << j for j, u in enumerate(conflicts) if rows.issuperset(u))

    def partitions(n):
        if not n:
            yield ()
            return
        for g in partitions(n - 1):
            b = 1 << (n - 1)
            for i, v in enumerate(g):
                yield (*g[:i], v | b, *g[i + 1 :])
            yield (*g, b)

    parts = list(partitions(len(blocks)))
    assert len(parts) == 203

    @cache
    def receives(x, m, kind):
        if kind == "plain":
            return {x & m}
        if kind == "erased":
            return {(b, x & m & ~b) for b in bits if b & m} or {(0, 0)}
        return {x & m} | {(x ^ b) & m for b in bits}

    out = {}
    for kind in ("plain", "erased", "error"):
        lost = []
        for m in range(512):
            lost.append(
                sum(
                    1 << j
                    for j, g in enumerate(conflicts)
                    if set.intersection(*(receives(x, m, kind) for x in g))
                )
            )
        data = []
        for part in parts:
            obligations = r.reduce(int.__or__, map(forbidden, part), 0)
            ok = [i for i, b in enumerate(lost) if not b & obligations]
            if not ok:
                continue
            k = min(map(int.bit_count, ok))
            data.append(
                [
                    k + (len(part) - 1).bit_length(),
                    part,
                    [i for i in ok if i.bit_count() == k],
                ]
            )
        groups = {}
        for charge in range(1, 7):
            a = [v for v in data if len(v[1]) == charge]
            if not a:
                continue
            best = min(v[0] for v in a)
            wins = [v for v in a if v[0] == best]
            transitions = 0
            for _, part, masks in wins:
                for m in masks:
                    for mask in part:
                        bins = defaultdict(set)
                        for i, block in enumerate(blocks):
                            if mask >> i & 1:
                                for x in block:
                                    for u in receives(x, m, kind):
                                        bins[u].add(x)
                        for s in bins.values():
                            for e, j in contexts:
                                assert r.reduce(
                                    int.__and__, (opts[j][x | e] for x in s)
                                )
                                transitions += 1
            groups[charge] = dict(
                best=best, count=len(wins), winners=wins, checks=transitions
            )
        out[kind] = groups
    return dict(
        obstructions=[[v, bad[v][0]] for v in conflicts],
        prices=out,
        control=r.repairs(),
    )


def run(times, inputs):
    result = {
        s: exchange(s, times.setdefault(s, {})) for s in ("2", "3", "6", "6signed")
    }
    turns = [
        rotation(f, m, times.setdefault(f"{f['z']}/{m}", {}))
        for f in get("rotations")
        for m in range(2)
    ]
    return dict(
        exchange=result,
        rotations=turns,
        repairs=repairs(),
        paid=priced(times.setdefault("panel", {})),
    )
