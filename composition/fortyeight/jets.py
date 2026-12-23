"""Enumerate all attaining decision trees by their two marked traces."""

import operator
from collections import Counter
from functools import cache, reduce

from .common import old, past


def run(times, inputs, inspect=None):
    data = past(45, "jets")
    w = Counter(reduce(operator.iadd, past(34, "optics")["jets"], []))
    b, c = data["added"]

    def label(x):
        return sum(x & t == t for t in data["code"]) % 2

    @cache
    def solve(g):
        if len(set(map(label, g))) == 1:
            return {(0, 0, 0): Counter({((), ()): 1})}
        C = sum(w[x] for x in g if x < 128)
        out = {}
        for i in range(9):
            f = frozenset(x for x in g if x >> i & 1)
            if not f or f == g:
                continue
            for (p, u, v), A in solve(f).items():
                for (q, h, k), B in solve(g - f).items():
                    key = (p + q + C, u + h + (b in g), v + k + (c in g))
                    target = out.setdefault(key, Counter())
                    for (left, r), n in A.items():
                        for (a, d), m in B.items():
                            target[
                                ((i,) if b in g else ()) + left + a,
                                ((i,) if c in g else ()) + r + d,
                            ] += n * m
        z = {}
        for p, u, v in sorted(out):
            if not any(j <= u and k <= v for _, j, k in z):
                z[p, u, v] = out[p, u, v]
        return z

    trees = solve(frozenset(w) | {b, c})
    assert list(map(list, trees)) == data["planes"][3]
    paths = old("jets")[3][2:4]

    def tags(ids):
        return set().union(*(set(list(trees.values())[i]) for i in ids))

    tie = paths[0][0][2]
    choices = tags(tie)
    if inspect:
        return inspect(tie, tags, paths)

    def cost(path, t):
        layers = [tags(ids) for x, y, ids, j in path[1:-1]]
        dp = {t: 0}
        for L in layers + [{t}]:
            best = min(dp.values()) + 1
            dp = {q: min(best, dp.get(q, best)) for q in L}
        return dp[t]

    hist = Counter(tuple(cost(path, t) for path in paths) for t in choices)
    return {
        "tie": tie,
        "counts": [
            [i, A.total(), len(A)] for i, A in enumerate(trees.values()) if i in tie
        ],
        "shared": len(set.intersection(*(tags([i]) for i in tie))),
        "cycles": sorted(hist.items()),
    }
