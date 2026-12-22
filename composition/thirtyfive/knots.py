"""Resolve connected components separately with the saved clique inequalities."""

from .common import get, past
from math import floor


def run(times, inputs):
    import highspy as hi
    import numpy as np

    d = get("knots")
    edges = past(33, "knots")["cycles"]["edges"]
    adj = {}
    for i, j in edges:
        adj.setdefault(i, set()).add(j)
        adj.setdefault(j, set()).add(i)
    left = set(adj)
    results = []
    while left:
        comp = set()
        todo = {min(left)}
        while todo:
            x = todo.pop()
            comp.add(x)
            todo.update(adj[x] - comp)
        left -= comp
        vs = sorted(comp)
        ids = {v: j for j, v in enumerate(vs)}
        prior = comp.intersection(d["independent"])
        cover = [g for g in d["cliques"] if g[0] in comp]
        assert all(set(g) <= comp for g in cover)
        if len(cover) == len(prior):
            results.append([len(vs), len(cover), sorted(prior), len(cover), 0])
            continue
        n = len(ids)
        h = hi.Highs()
        for k, v in [
            ("output_flag", False),
            ("threads", 1),
            ("time_limit", 180.0),
            ("mip_rel_gap", 0.0),
        ]:
            h.setOptionValue(k, v)
        h.addVars(n, np.zeros(n), np.ones(n))
        h.changeColsCost(n, np.arange(n), -np.ones(n))
        h.changeColsIntegrality(n, np.arange(n), np.ones(n, dtype=np.uint8))
        for g in cover + [[u, v] for u in vs for v in adj[u] if u < v]:
            h.addRow(0, 1, len(g), [ids[v] for v in g], np.ones(len(g)))
        h.setSolution(n, np.arange(n), np.array([float(i in prior) for i in vs]))
        h.run()
        w = [i for i, v in zip(vs, h.getSolution().col_value) if v > 0.5]
        assert len(w) >= len(prior) and all(not adj[i].intersection(w) for i in w)
        results.append(
            [
                n,
                len(cover),
                w,
                min(len(cover), floor(-h.getInfo().mip_dual_bound + 1e-6)),
                h.getInfo().mip_node_count,
            ]
        )
    common = set.intersection(
        *[{a for a, b in r} for pair in d["rotations"] for r in pair]
    )
    readers = []
    for a in sorted(common):
        u, v = [
            sorted(set(dict(pair[i])[a] for pair in d["rotations"])) for i in [0, 1]
        ]
        readers.append([a, u, v, sorted(set(u) & set(v))])
    return dict(components=results, readers=readers)
