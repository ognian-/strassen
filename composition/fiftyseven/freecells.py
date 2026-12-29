"""Two available pairs when just the opposite singleton is retained."""

from itertools import combinations

from ._oneaxis import BAD, cases, meet, orbits, value


def common(F, V, G, W):
    points = set(V & W)
    points.update(t for t in V if any(not value(g, *t) for g in G))
    points.update(t for t in W if any(not value(f, *t) for f in F))
    for f in F:
        for g in G:
            if f != g:
                points.update(t for t in meet(f, g) if all(value(v, *t) for v in BAD))
    return F & G, points


def run(times, inputs):
    logs = []
    for A, r in orbits(3).items():
        v = list(cases(A))
        results = []
        for (X, F, V), (Y, G, W) in combinations(v, 2):
            if not set(X).isdisjoint(Y):
                continue
            L, K = common(F, V, G, W)
            if L or K:
                results.append([X, Y, sorted(map(str, L)), sorted(K)])
        logs.append(
            {
                "pairs": A,
                "orbit": r,
                "next": [[Y, sorted(map(str, F)), sorted(V)] for Y, F, V in v],
                "two": results,
            }
        )
    return logs
