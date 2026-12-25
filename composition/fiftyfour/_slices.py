"""Prove a candidate optimal by bounds verified on integers at every search node."""

from collections import Counter

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from ._pages import ACTIVE, page, pages

S = 2**20


def bound(keys, W, H, B):
    # Floating point only proposes prices and a branching order.
    where = {z: i for i, z in enumerate(keys)}
    m = len(keys)
    rows = [0] * m
    cols = list(range(m))
    weight = {p: page(*p)[1] for p in keys}
    items = list(weight.values())
    for v, p in enumerate(H, 1):
        for j in p:
            rows.append(v)
            cols.append(where[j])
            items.append(-1)
        rows.append(v)
        cols.append(m + v - 1)
        items.append(1)
    M = coo_matrix((items, (rows, cols)), shape=(1 + len(H), m + len(H))).tocsc()
    y = np.zeros(1 + len(H))
    y[0] = B
    F = np.r_[list(W.values()), -np.array(list(H.values()))]
    res = linprog(F, M, y, bounds=(0, 1))
    assert res.success
    ratios = (-S * res.ineqlin.marginals).round().astype(int).tolist()
    lam = max(0, ratios[0])
    sur = {i: -lam * weight[i] - S * w for i, w in W.items()}
    ub = lam * B
    for (p, h), z in zip(H.items(), ratios[1:], strict=True):
        z = max(0, min(h * S, z))
        ub += h * S - z
        for i in p:
            sur[i] += z
    ub += sum(max(0, x) for x in sur.values())
    split = max(
        keys, key=lambda i: weight[i] * min(res.x[where[i]], 1 - res.x[where[i]])
    )
    return ub, sur, split


def check(T, b, score, solution):
    d = {p: page(*p)[1] for p in pages(b)}
    c = {p: page(*p)[2] for p in d}
    assert set(solution) <= set(c) and sum(d[i] for i in solution) <= b - ACTIVE
    assert (
        sum(h for p, h in T.items() if not solution.isdisjoint(p))
        - sum(c[i] for i in solution)
        == score
    )
    nodes = 0

    def rec(P, H, B, t):
        nonlocal nodes
        nodes += 1
        assert t <= score
        W = {i: k for i, k in P.items() if d[i] <= B}
        while True:
            Y = Counter()
            for path, h in H.items():
                u = tuple(i for i in path if i in W)
                if len(u) == 1:
                    W[u[0]] -= h
                elif u:
                    Y[u] += h
            H = Y
            g = Counter()
            for p, z in H.items():
                for i in p:
                    g[i] += z
            use = {i: r for i, r in W.items() if r < g[i]}
            if len(use) == len(W):
                break
            W = use
        if not W:
            return
        ub, sur, k = bound(list(W), W, H, B)
        slack = ub + S * (t - score - 1)
        if slack < 0:
            return
        yes = {i for i in W if sur[i] > slack}
        no = {i for i in W if -sur[i] > slack}
        if not yes and not no:
            rec({i: r for i, r in W.items() if i != k}, H, B, t)
            yes = {k}
        remaining = B - sum(d[i] for i in yes)
        if remaining >= 0:
            rest = {p: z for p, z in H.items() if not yes.intersection(p)}
            base = t + sum(H.values()) - sum(rest.values()) - sum(W[i] for i in yes)
            rec(
                {i: r for i, r in W.items() if i not in yes | no}, rest, remaining, base
            )

    rec(c, T, b - ACTIVE, 0)
    return nodes
