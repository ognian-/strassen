"""Measure cheap proxies on minimum complexes and the next pair of gate edits."""

from collections import Counter
from itertools import combinations

from ..fortysix.compiler import graph, plan
from .common import get, past


def cells(data, study):
    # Precompute all incidence degrees. Score one offered step per start.
    labels = {v: a for v, a, _ in data["labels"]}
    neighbors = {v: [] for v in labels}
    for x, y, k, r, d in study["edges"]:
        neighbors[x].append(y)
        neighbors[y].append(x)
    low = set(data["approx"])
    d = {v: min((v ^ x).bit_count() for x in low) for v in labels}
    out = []
    for rule in (
        lambda x, y: len(neighbors[y]),
        lambda x, y: -len(neighbors[y]),
        lambda x, y: d[y],
        lambda x, y: -d[y],
        lambda x, y: sum(
            (x & ~m) == v and (y & ~m) == v and m.bit_count() == 2
            for v, m in data["cells"]
        ),
    ):
        count = ties = 0
        for x, N in neighbors.items():
            f = min(rule(x, y) for y in N)
            group = [y for y in N if rule(x, y) == f]
            count += labels[x] != labels[min(group)]
            ties += len(group) > 1
        out.append([count, ties])
    return out


def compiler(prog):
    # All squares through a cut in two forward directions. Lower-degree
    # paths are cheaper to enumerate, but a sparse successor may be dead.
    m, L, E, V = graph(prog)
    V(m)
    stats = Counter()
    for _ in range(48):
        G = E(m)
        R = {y: {w for _, w in E(y)} for _, y in G}
        squares = Counter()
        for (i, u), (j, v) in combinations(G, 2):
            t = m ^ 1 << i ^ 1 << j
            if t not in R[u] & R[v]:
                continue
            for y in (u, v):
                squares[y] += 1
            mixed = len(L(m)) + len(L(t)) - len(L(u)) - len(L(v))
            stats["squares"] += 1
            stats["coupled"] += mixed != 0
            stats["mixed_sum"] += mixed

        def penalty(q):
            return V(q[1])[2]

        win = min(G, key=lambda t: (penalty(t), t[0]))
        for tag, f in [
            ("first", lambda y: 0),
            ("few", lambda y: squares[y]),
            ("many", lambda y: -squares[y]),
            ("load", lambda y: len(L(y))),
        ]:
            j, y = min(G, key=lambda t: (f(t[1]), t[0]))
            stats[tag] += penalty((j, y)) == penalty(win)
            stats[tag + "_dead"] += V(y)[2] == 999
        m = win[1]
    return dict(stats)


def run(times, inputs):
    z = past(45, "third")
    return dict(
        local=[
            cells(a, b)
            for a, b in zip(
                get("morse", inputs), get("curvature", inputs)["graphs"], strict=True
            )
        ],
        gates=[[j, compiler(plan(z["cases"][j][1:]))] for j in (19, 7, 231, 443)],
    )
