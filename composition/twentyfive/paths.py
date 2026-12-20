"""Boundary-labelled tree contractions, transported costs and probes."""

import json
from collections import Counter, defaultdict
from functools import cache
from heapq import heappop, heappush
from itertools import pairwise
from time import perf_counter

from ..campaign23 import ARCHIVE as XXIII
from ..campaign24 import ARCHIVE
from ..twentyfour.grid import direct, reduce_rows
from ..twentythree.paths import flow, reader, replace, verify_maps, vii


def opt(v):
    return [j for j, t in enumerate(v) if t == min(v)]


def nodes(tree):
    if isinstance(tree, int):
        return 1 << tree, []
    a, x = nodes(tree[0])
    b, y = nodes(tree[1])
    return a | b, [*x, *y, (a, b)]


def compile_grid(values, shapes):
    @cache
    def states(mask):
        mm = int(f"{mask:08b}"[::-1], 2)
        x = [j for j in range(256) if not j & ~mm]
        y = [j for j in range(256) if not j & mm]
        table = [tuple(values[i | j] for j in y) for i in x]
        slots = {}
        lookup = {}
        for i, t in zip(x, table):
            lookup[i] = slots.setdefault(t, len(slots) + 1) if any(t) else 0
        return mm, lookup, len(reduce_rows(table)), slots

    @cache
    def table(left, right):
        _, a, ar, A = states(left)
        _, b, br, B = states(right)
        _, c, cr, C = states(left | right)
        out = {}
        for i, v in a.items():
            for j, w in b.items():
                t = c[i | j]
                if out.setdefault((v, w), t) != t or (not v or not w) and t:
                    raise ArithmeticError("quotient")
        return {k: v for k, v in out.items() if v}, ar * br * cr

    bill = []
    sizes = {}
    lookups = [states(1 << j) for j in range(8)]
    scalar = {i: v[0] for v, i in states(255)[3].items()} | {0: 0}
    for blocks in shapes:
        costs = [0, 0]
        for a, b in blocks:
            rule, r = table(a, b)
            sizes[a, b] = len(rule)
            costs[0] += len(rule)
            costs[1] += r
        for x in range(256):
            atoms = {1 << j: lookup[x & m] for j, (m, lookup, rank, states_) in enumerate(lookups)}
            for a, b in blocks:
                atoms[a | b] = table(a, b)[0].get((atoms[a], atoms[b]), 0)
            if scalar[atoms[255]] != values[x]:
                raise ArithmeticError("literal")
        bill.append(costs)
    return bill, sizes


def transport(root, shapes, costs, edges, marked):
    adj = defaultdict(list)
    changes = {}
    for a, b in edges:
        for i, j in ((a, b), (b, a)):
            remove = shapes[i] - shapes[j]
            add = shapes[j] - shapes[i]
            if len(add) != 2 or len(remove) != 2:
                raise ArithmeticError("rotation")
            switched = {a | b for a, b in shapes[i]} ^ {a | b for a, b in shapes[j]}
            mixed = sum(bool(x & marked and x & ~marked) for x in switched)
            reload = sum(costs[t] for t in add)
            charge = (1, mixed, reload)
            changes[i, j] = charge
            adj[i].append((j, sum(charge)))
    inf = 1 << 40
    d = [inf] * len(shapes)
    d[root] = 0
    previous = [[] for _ in d]
    queue = [(0, root)]
    while queue:
        x, i = heappop(queue)
        if x != d[i]:
            continue
        for j, q in adj[i]:
            if x + q < d[j]:
                previous[j] = []
                d[j] = x + q
                heappush(queue, (x + q, j))
            if x + q == d[j]:
                previous[j].append(i)
    if any(d[j] > d[i] + sum(q) for (i, j), q in changes.items()):
        raise ArithmeticError("lower")
    paths = [None] * len(d)
    ways = [0] * len(d)
    for j in sorted(range(len(d)), key=d.__getitem__):
        if j == root:
            paths[j] = [(j,)]
            ways[j] = 1
            continue
        ways[j] = sum(ways[i] for i in previous[j])
        paths[j] = sorted([p + (j,) for i in previous[j] for p in paths[i]])[:2]
        for w in paths[j]:
            if sum(sum(changes[u, v]) for u, v in pairwise(w)) != d[j]:
                raise ArithmeticError("route")
    return d, paths, ways, changes


def probes(scores, walks, boundary):
    choices = [set(opt(row)) for row in scores]

    def valid(features):
        seen = {}
        for a, x in zip(choices, features):
            seen[x] = a & seen.get(x, a)
        return all(seen.values())

    hybrids = []
    alone = []
    for k, r in enumerate(walks):
        if valid(r):
            alone.append([1, k + 1, 1 + max(r)])
    for i, v in enumerate(boundary):
        if valid(v):
            alone.append([2, i, 1])
    for k, r in enumerate(walks):
        for i, v in enumerate(boundary):
            h = list(zip(r, v))
            if valid(h):
                trials = [2 + x for x in r]
                hybrids.append([k + 1, i, max(trials), sum(trials), len(set(h))])
    informative = [v for v in hybrids if v[-1] == 6]
    if len(informative) != 320:
        raise ArithmeticError("hybrid control")
    return dict(
        common=sorted(set.intersection(*choices)),
        single=alone,
        pairs=Counter(v[-1] for v in hybrids),
        cheapest=min(hybrids, key=lambda v: (v[2], v[3], v[0], v[1])),
        identify=min(informative, key=lambda v: (v[2], v[3], v[0], v[1])),
    )


def run(times, inputs):
    t = perf_counter()
    geom = json.loads((XXIII / "paths.json").read_text())["geometry"]
    maps = [[tuple(w) for w in q] for q in geom["maps"]]
    verify_maps(maps)
    read, other = [reader([tuple(e) for e in v]) for v in geom["chords"]]
    mirror = geom["mirror"]
    trees = vii.planar(0, 8)
    ids = {tr: i for i, tr in enumerate(trees)}
    edges = sorted(
        (i, ids[w]) for i, tr in enumerate(trees) for w in vii.rotations(tr) if i < ids[w]
    )
    shapes = [nodes(tr)[1] for tr in trees]
    adj = [set(w) for w in shapes]
    prior = {tuple(r["cells"]): r for r in json.loads((ARCHIVE / "paths.json").read_text())["grid"]}
    grid = json.loads((ARCHIVE / "grid.json").read_text())["rows"]
    allpaths = []
    solved = {}
    records = []
    for g in grid:
        m = g["mask"]
        old = prior[tuple(g["sites"])]
        if direct(m) != g["values"]:
            raise ArithmeticError("tensor")
        paid, costs = compile_grid(g["values"], shapes)
        raw, dense = map(list, zip(*paid))
        plans = []
        for root in (0, mirror[0]):
            d, paths, ways, changes = transport(root, adj, costs, edges, old["bits"])
            best = opt(raw)
            end = min(d[j] for j in best)
            goal = [j for j in best if d[j] == end]
            once = [x + y for x, y in zip(raw, d)]
            # Charge a block of contractions as well as a single arrival.
            repeat = [10 * x + y for x, y in zip(raw, d)]
            runs = []
            for j in sorted(set(goal + opt(once) + opt(repeat))):
                w = paths[j][0]
                cost = (
                    [sum(v) for v in zip(*(changes[e] for e in pairwise(w)))]
                    if len(w) > 1
                    else [0] * 3
                )
                runs.append([j, w, cost])
            plans.append(
                dict(
                    root=root,
                    distance=d,
                    ways=ways,
                    end=goal,
                    once=opt(once),
                    repeat=opt(repeat),
                    routes=runs,
                )
            )
            solved[m, root] = (paid, d, ways, changes)
            for j in range(len(trees)):
                if ways[j] < 2:
                    continue
                a, b = paths[j]
                q = next(i for i in range(len(a)) if a[i] != b[i])
                loop = a + b[-2::-1]
                reflected = tuple(mirror[x] for x in loop)
                images = [read(loop), read(reflected), other(loop), other(reflected)]
                r, s, t0, z = maps
                if (
                    replace(images[0], r) != images[1]
                    or replace(images[0], s) != images[2]
                    or replace(images[1], s) != images[3]
                    or replace(images[2], t0) != images[3]
                    or replace(images[3], z) != images[1]
                ):
                    raise ArithmeticError("based tie")
                if not flow(images[0]):
                    raise ArithmeticError("same path")
                allpaths.append([m, root, j, d[j], q, a, b, images])
        records.append(
            dict(
                mask=m,
                rule=raw,
                dense=dense,
                opt=opt(raw),
                dense_opt=opt(dense),
                tables=[[a, b, v] for (a, b), v in sorted(costs.items())],
                plans=plans,
            )
        )
    times["trees"] = perf_counter() - t
    t = perf_counter()
    for (m, root), (paid, d, ways, costs) in solved.items():
        n = sum(1 << (-i % 4) for i in range(4) if m >> i & 1)
        otherp, b, w, x = solved[n, mirror[root]]
        for j, k in enumerate(mirror):
            if (paid[j], d[j], ways[j]) != (otherp[k], b[k], w[k]):
                raise ArithmeticError("transport")
        for (i, j), v in costs.items():
            if v != x[mirror[i], mirror[j]]:
                raise ArithmeticError("edge cost")
    walks = list(zip(*(prior[tuple(r["sites"])]["walks"] for r in grid)))
    boundary = list(zip(*(r["values"] for r in grid)))
    modes = {"rule": [r["rule"] for r in records], "dense": [r["dense"] for r in records]}
    for i in range(2):
        for k in (1, 10):
            modes[f"root{i}_{k}"] = [
                [k * x + y for x, y in zip(r["rule"], r["plans"][i]["distance"])] for r in records
            ]
        modes[f"root{i}_best"] = [
            [r["plans"][i]["distance"][j] if j in r["opt"] else 10**9 for j in range(429)]
            for r in records
        ]
    probes_ = {name: probes(f, walks, boundary) for name, f in modes.items()}
    times["probes"] = perf_counter() - t
    # Keep every tie count. Store one path pair for each distinct old
    # signed circuit and its first divergent edge, in original visit order.
    trials = []
    seen = set()
    for x in allpaths:
        m, root, j, d, q, a, b, p = x
        k = (a[q - 1], a[q], b[q], p[0])
        if k not in seen:
            seen.add(k)
            trials.append(x)
    return dict(
        vertices=len(trees),
        edges=len(edges),
        replays=6 * 429 * 256,
        records=records,
        probes=probes_,
        ties=len(allpaths),
        examples=trials,
    )
