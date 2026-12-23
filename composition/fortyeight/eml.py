"""Price, replay and common optimal moves on the same live-mask graph."""

from collections import Counter, defaultdict
from random import Random

from ..fortysix.compiler import graph, plan
from .common import past
from .compiler import programs


def audit(program, seed):
    full, L, E, V = graph(program)
    p = list(range(1, 67))
    Random(seed).shuffle(p)
    order = sorted(p, key=lambda i: p[i - 1])
    layers = [{full}]
    labels = {}
    moves = {}
    good = {}
    for t in range(49):
        following = set()
        for m in layers[t]:
            live_counts = L(m)
            edges = dict(E(m))
            moves[m] = edges
            following.update(edges.values())
            charge = sum(max(0, len(live_counts) - k) for k in (14, 15))
            good[m] = frozenset(
                i
                for i, y in edges.items()
                if V(m)[2] < 999 and V(m)[2] == charge + V(y)[2]
            )
            labels[m] = (
                tuple(min(3, live_counts[i]) for i in order if i in live_counts),
                sum(i for i in live_counts if live_counts[i] == 1) % 2,
            )
        layers.append(following)
    rows = []
    for mode in ("parity", "bit21", "gate42", "available", "optimal", "mask"):
        cur = {full: (1, ())}
        stats = Counter()
        example = None
        for layer in layers[1:49]:
            nxt = {}
            for m, (cost, path) in cur.items():
                for i, y in moves[m].items():
                    r = (
                        cost + sum(max(0, len(L(y)) - k) for k in (14, 15)),
                        path + (i,),
                    )
                    if y not in nxt or r[0] < nxt[y][0]:
                        nxt[y] = r
            groups = defaultdict(list)
            for y in nxt:
                mark = {
                    "parity": 0,
                    "bit21": y >> 21 & 1,
                    "gate42": 42 in moves[y],
                    "available": frozenset(moves[y]),
                    "optimal": good[y],
                    "mask": y,
                }[mode]
                groups[labels[y], mark].append(y)
            cur = {}
            for group in groups.values():
                best = min((nxt[y] for y in group), key=lambda x: x[0])
                cur.update((y, best) for y in group)
                viable = [y for y in group if V(y)[2] < 999]
                if len(viable) > 1:
                    stats["merged"] += 1
                    common = frozenset.intersection(*(good[y] for y in viable))
                    stats["one_move"] += bool(common)
                    if common and example is None:
                        example = [viable, sorted(common)]
            assert set(cur) == layer
        r, path = cur[0]
        u = full
        broken = None
        for t, i in enumerate(path):
            if i not in moves[u]:
                broken = [t, u, i]
                break
            u = moves[u][i]
        assert r <= V(full)[2] and (broken or (u == 0 and r == V(full)[2]))
        rows.append([mode, r, broken, dict(stats), example])
    return [seed, V(full)[2], rows]


def solve(row):
    j, p, _ = row
    return [j, [audit(p, s) for s in (2, 3)]]


def run(times, inputs):
    from multiprocessing import Pool

    ref = plan(past(45, "third")["cases"][1874][1:])
    with Pool(3) as pool:
        return pool.map(solve, [("1874", ref, None), *programs()])
