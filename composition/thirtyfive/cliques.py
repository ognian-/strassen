"""Find an independently verifiable fractional clique cover."""

from .common import past, get
from random import Random
from collections import Counter


def run(times, inputs):
    import highspy as hi
    import numpy as np

    adj = {}
    for i, j in past(33, "knots")["cycles"]["edges"]:
        adj.setdefault(i, set()).add(j)
        adj.setdefault(j, set()).add(i)
    V = sorted(adj)
    ids = {i: k for k, i in enumerate(V)}
    n = len(V)
    h = hi.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("threads", 1)
    h.addVars(n, np.zeros(n), np.full(n, hi.kHighsInf))
    h.changeColsCost(n, np.arange(n), -np.ones(n))
    groups = {}

    def add(g):
        g = tuple(sorted(g))
        if g not in groups:
            groups[g] = len(groups)
            h.addRow(0, 1, len(g), [ids[i] for i in g], [1.0] * len(g))

    for g in get("knots")["cliques"]:
        add(g)
    rng = Random(35)
    steps = []

    def visit(removed, limit):
        active = set(V) - removed
        h.changeColsBounds(
            n,
            np.arange(n),
            np.zeros(n),
            np.array([hi.kHighsInf if i in active else 0 for i in V]),
        )
        idle = 0
        for _ in range(90):
            h.run()
            assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
            s = h.getSolution()
            x = dict(zip(V, s.col_value))
            if -h.getObjectiveValue() < limit - 1e-4:
                v = [
                    (max(0, round(-z * 10**7)), g)
                    for g, z in zip(groups, s.row_dual)
                    if z < -1e-8
                ]
                counts = Counter()
                for w, g in v:
                    for i in g:
                        counts[i] += w
                v.extend(
                    (10**7 - counts[i], [i])
                    for i in sorted(active)
                    if counts[i] < 10**7
                )
                bill = sum(w for w, g in v)
                if bill < limit * 10**7:
                    steps.append([len(groups), bill, limit])
                    return [None, v]
            old = len(groups)
            positive = {i for i in active if x[i] > 1e-6}
            for v in sorted(positive):
                g = [v]
                z = adj[v] & positive
                while z:
                    i = max(sorted(z), key=lambda j: (x[j] + rng.random() * 0.15))
                    g.append(i)
                    z = z & adj[i]
                if sum(x[i] for i in g) > 1.000001:
                    z = adj[v].copy()
                    for i in g[1:]:
                        z.intersection_update(adj[i])
                    while z:
                        i = min(z)
                        g.append(i)
                        z.intersection_update(adj[i])
                    add(g)
            if old == len(groups):
                idle += 1
                if idle >= 4:
                    break
            else:
                idle = 0
        i = max(
            sorted(positive),
            key=lambda j: (min(x[j], 1 - x[j]) * (1 + len(adj[j] & positive))),
        )
        assert 0 < x[i] < 1 and len(steps) < 160
        return [
            i,
            visit(removed | {i}, limit),
            visit(removed | {i} | adj[i], limit - 1),
        ]

    proof = visit(set(), 189)
    return dict(steps=steps, proof=proof)
