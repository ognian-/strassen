"""Which purchasing symmetries lift to the signed physical system?"""

from itertools import product
from ..forty.common import get, past
from ..thirtyfive.digits import system


def refine(clauses, groups):
    price, n, rows = system(clauses, groups)
    graph = [[] for _ in range(n + len(rows))]
    colors = [int(i < price) for i in range(n)]
    for j, (b, x, y) in enumerate(rows):
        colors.append(2 if j < 429 else 3 if j < len(clauses) else 4 if b == 0 else 5)
        for sign, t in enumerate((x, y)):
            for a in t:
                graph[n + j].append((sign, a))
                graph[a].append((sign, n + j))
    return graph, colors, n + 429, n + len(clauses)


def compare(items, hits):
    from collections import Counter

    graph = []
    colors = []
    layouts = []
    for j, (g, c, start, end) in items:
        z = len(colors)
        graph.extend([[(s, v + z) for s, v in row] for row in g])
        colors.extend(c)
        layouts.append([j, z, len(colors), z + start, z + end])
    steps = 0
    while True:
        index = {}
        nxt = []
        for color, adj in zip(colors, graph):
            key = color, tuple(sorted((s, colors[i]) for s, i in adj))
            nxt.append(index.setdefault(key, len(index)))
        if len(set(colors)) == len(index):
            break
        colors = nxt
        steps += 1
    keys = {}
    trials = []
    for j, z, h, start, end in layouts:
        key = tuple(sorted(Counter(colors[z:h]).items()))
        k = keys.setdefault(key, len(keys))
        trials.append([j, k, colors[start:end]])
    candidates = [
        [x, y, u, v]
        for x, k, c in trials
        for y, t, d in trials
        if x < y and k == t
        for u in hits
        for v in hits
        if sorted(c[i] for i in u) == sorted(d[i] for i in v)
    ]
    return dict(
        colors=len(index), iterations=steps, layouts=trials, candidates=candidates
    )


def run(times, inputs):
    S = sorted(set.intersection(*(set(q["separate"][0]) for q in past(30, "digits"))))
    panels = past(34, "digits")
    out = []
    for (e, ref, cs, h), record in zip(past(37, "digits"), get("digits"), strict=True):
        hits = record["hits"]
        L, R = [sorted(set(z)) for z in zip(*hits)]
        assert set(product(L, R)) == set(map(tuple, hits))

        raw = [(j, refine(S + e, panels[0]["rows"][j][0])) for j in range(360, 400, 2)]
        tests = []
        for mask in range(16):
            panel = []
            for j, (g, c, start, end) in raw:
                adj = [
                    [(sign, v) for sign, v in row if mask >> (max(c[u], c[v]) - 2) & 1]
                    for u, row in enumerate(g)
                ]
                panel.append((j, (adj, c, start, end)))
            z = compare(panel, hits)
            tests.append(
                [
                    mask,
                    z["colors"],
                    z["iterations"],
                    [k for j, k, h in z["layouts"]],
                    len(z["candidates"]),
                ]
            )
        out.append(tests)
    return out
