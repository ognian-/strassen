"""Measured responses and exact live-cut costs on the arithmetic DAG."""

from ..thirtynine.compiler import c
from functools import cache
from itertools import combinations
from math import sqrt
from collections import Counter, defaultdict


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def sq(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b, strict=True))


def midpoint(a, b, t):
    # Minimize hyperbolic distance to t along a straight Klein chord.
    v = [x - y for x, y in zip(b, a)]
    u, w = 1 - dot(a, t), dot(v, t)
    g, h, k = 1 - dot(a, a), dot(a, v), dot(v, v)
    den = u * k + w * h
    if den <= 0:
        return
    q = (w * g - u * h) / den
    if 1.0e-12 < q < 1 - 1.0e-12:
        return q, tuple(x + q * d for x, d in zip(a, v))


def hyp(a, b):
    return (1 - dot(a, b)) / sqrt((1 - dot(a, a)) * (1 - dot(b, b)))


@cache
def coords(H):
    pi = [2 / (2 + sum(H))] + [v / (2 + sum(H)) for v in H]
    spectral = [
        abs(sum((-1) ** ((i & j).bit_count()) * x for i, x in enumerate(pi)))
        for j in range(1, 4)
    ]
    p = [v / sum(H) for v in H]
    lift = tuple(map(sqrt, pi))
    return H, lift, lift[1:], spectral, p


def run(times, inputs):
    tag, _, plan = next(iter(c.schedules()))
    args = {i: {abs(x), abs(y)} for i, (_, x, y) in enumerate(plan["ops"], 19)}
    outputs = set(map(abs, plan["outputs"]))
    users = defaultdict(set)
    for i, values in args.items():
        for v in values:
            users[v].add(i)
    for i in outputs:
        users[i].add(0)
    full = sum(1 << i for i in args)
    masks = {i: sum(1 << j for j in v) for i, v in users.items()}
    demands = {i: sum(1 << j for j in v) for i, v in args.items()}
    graph = {}

    @cache
    def profile(left):
        # The response to dropping one named read tests if it is final.
        hist = Counter(
            min(3, (u & (left | 1)).bit_count())
            for i, u in masks.items()
            if not (left >> i) & 1
        )
        return tuple(2 * hist[j] + 1 for j in [1, 2, 3])

    def live(m):
        return (sum(profile(m)) - 3) // 2

    @cache
    def solve(left):
        if not left:
            graph[left] = []
            return 0
        all_ = []
        for i, m in demands.items():
            if left >> i & 1 and not left & m:
                w = left ^ (1 << i)
                if live(w) > 17:
                    continue
                q = solve(w)
                all_.append((i, w, min(999, q + max(0, live(w) - 14))))
        graph[left] = all_
        return min([999] + [q for i, w, q in all_])

    optimum = solve(full) + max(0, live(full) - 14)
    assert optimum == 65
    target = coords(profile(0))

    def scores(m):
        H, lift, y, spec, p = coords(profile(m))
        return (
            live(m),
            sq(H, target[0]),
            sq(lift, target[1]),
            hyp(y, target[2]),
            sq(spec, target[3]),
            sq(p, target[4]),
        )

    @cache
    def choose(opts):
        i0 = min(opts)
        raw = [(i, w, scores(w)) for i, w in opts]
        selected = [i0] + [
            min((round(z[j], 12), i, w) for i, w, z in raw)[1:] for j in range(6)
        ]
        best = selected[4]
        low = scores(best[1])[3]
        cert = None
        for (i, u), (j, v) in combinations(opts, 2):
            a, b = [coords(profile(m))[2] for m in (u, v)]
            res = midpoint(a, b, target[2])
            if not res:
                continue
            t, p = res
            val = hyp(p, target[2])
            if val < low - 1.0e-12:
                low = val
                best = min(
                    (round(hyp(p, y), 12), s, w) for y, s, w in [(a, i, u), (b, j, v)]
                )[1:]
                cert = [i, j, round(t, 12), round(val, 12)]
        return selected + [best], cert

    by = [defaultdict(list) for _ in range(4)]
    stats = [Counter() for _ in range(8)]
    interior = diff = decisions = dead = arcs = pruned = 0
    first = None
    for m, edges in sorted(graph.items()):
        arcs += len(edges)
        if solve(m) == 999:
            dead += 1
            continue
        signature = (m.bit_count(), profile(m))
        replies = tuple(sorted(profile(w) for i, w, q in edges))
        for g, k in zip(
            by,
            [
                signature,
                (*signature, replies),
                (*signature, tuple((i, profile(w)) for i, w, q in edges)),
                (*signature, tuple(i for i, _, _ in edges)),
            ],
        ):
            g[k].append(m)
        opts = tuple((i, w) for i, w, q in edges if q != 999)
        pruned += len(edges) - len(opts)
        if len(opts) < 2:
            continue
        decisions += 1
        sel, cert = choose(opts)
        interior += int(cert is not None)
        diff += int(sel[-1] != sel[4])
        if cert and not first and sel[-1] != sel[4]:
            first = [m, profile(m), edges, sel, cert]
        costs = {(i, w): q for i, w, q in edges}
        for z, action in zip(stats, sel):
            loss = costs[action] - solve(m)
            z["regret"] += loss
            z["miss"] += int(loss > 0)
            z["max"] = max(z["max"], loss)

    def collisions(groups):
        hist = Counter()
        example = None
        for states in groups.values():
            if len(states) < 2:
                continue
            hist["ties"] += 1
            if len({tuple(i for i, w, q in graph[m]) for m in states}) > 1:
                hist["actions"] += 1
            if len({solve(m) for m in states}) > 1:
                hist["cost"] += 1
                if not example:
                    example = [
                        [m, profile(m), solve(m), graph[m]]
                        for m in [min(states, key=solve), max(states, key=solve)]
                    ]
        return [len(groups), hist, example]

    # Refine the observation by whole layers of named responses.
    # No cost-to-go or viability flag is in a signature.
    ids = {m: (m.bit_count(), profile(m)) for m in graph}
    depth = []
    for r in range(12):
        bins = defaultdict(list)
        for m in sorted(graph):
            if solve(m) != 999:
                bins[ids[m]].append(m)
        depth.append(collisions(bins)[:2])
        if len(bins) == len(graph) - dead:
            break
        pool = {}
        ids = {
            m: pool.setdefault(
                (ids[m], tuple((i, ids[w]) for i, w, q in edges)), len(pool)
            )
            for m, edges in graph.items()
        }
    assert depth[1] == collisions(by[2])[:2]
    paths = []
    for j in range(9):
        m = full
        steps = []
        while m:
            opts = tuple((i, w) for i, w, q in graph[m] if q < 999)
            if j < 8:
                i, w = choose(opts)[0][j]
            else:
                i, w = next((i, w) for i, w, q in graph[m] if q == solve(m))
            steps.append([i, live(w)])
            m = w
        c.replay(plan, [i for i, h in steps])
        paths.append([1 + sum(max(0, h - 14) for i, h in steps), steps])
    assert paths[-1][0] == optimum
    return dict(
        tag=tag,
        states=len(graph),
        arcs=arcs,
        dead=dead,
        screened=pruned,
        decisions=decisions,
        depth=depth,
        collisions=list(map(collisions, by)),
        interior=interior,
        different=diff,
        example=first,
        order=[
            "first",
            "live",
            "euclidean",
            "root",
            "hyperbolic",
            "walsh",
            "proportions",
            "rounded",
            "exact",
        ],
        scores=stats,
        paths=paths,
    )
