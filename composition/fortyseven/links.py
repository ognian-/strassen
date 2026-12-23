"""Redirect the approach via the other order. Recompute the closure after remarking."""

from collections import Counter
from fractions import Fraction
from itertools import combinations

from ..fortyfive.links import I, links, past, relax, routes


def distort(G, perms):
    # Reuse the same graph with one external mark renamed before
    # closing. Carry its priority with it, then measure travel.
    def remap(x):
        return 124 if x == 24 else x

    def vertex(v):
        return (v[0], tuple(map(remap, v[1])), v[2])

    J = {vertex(v): {vertex(w) for w in G[v]} for v in G}
    orders = [tuple(map(remap, p)) for p in perms]
    U = relax(G, perms, details=True)
    V = relax(J, orders, details=True, startmark=124)
    assert [(tuple(map(remap, a)), tuple(map(remap, b))) for a, b in U] == V
    counts = Counter(tuple(a[i] for i in [1, 3, 4]) for a, b in U + V)
    return [
        sorted(counts.items()),
        [
            [cap, (362 + cap - 1) // cap, 2 * ((181 + cap - 1) // cap), 181]
            for cap in (16, 32, 64, 128, 181, 362)
        ],
    ]


def run(times, inputs):
    ext = past(43, "diameter")["extensions"]
    out = []
    graphs = []

    def visit(orig, seed, G, mode):
        if orig is None:
            out.extend(distort(g, mode) for g in graphs[:2])
        elif orig != seed:
            if mode:
                graphs.append(G)
            A, B = [routes(orig, t, G, ext) for t in (seed, orig - seed)]
            rows = []
            for (lim, _, P, U), (_, _, Q, V) in zip(A, B):
                assert len({r[0] for r in P}) == len({r[0] for r in Q}) == 1
                a, b = P[0][0], Q[0][0]
                # Approach from a different branch via a shortest path of
                # adjacent transpositions. The original branch is still sealed.
                diff = sum(b.index(x) > b.index(y) for x, y in combinations(a, 2))
                assert diff == 1
                path = Q[0][-1][::-1]
                assert (
                    path[0] in seed
                    and path[-1] in orig - seed
                    and all(y in G[x] for x, y in zip(path, path[1:]))
                )
                # Physical approach to b is an external redirect. A
                # reversed internal path alone still buys the forbidden a.
                assert next(x[1] for x in path if x[1] not in {t[1] for t in orig}) == a
                # Service depends solely on the two masks, with the
                # same price for the four-point mask in both directions.
                masks = sorted([u, v] for f, u, v, path in P)
                assert masks == sorted([u, v] for f, u, v, path in Q)
                points = []
                for u, v in zip(U, V):
                    p = u[0]
                    points.append(
                        [
                            p,
                            u[-1][0],
                            v[-1][0],
                            str(Fraction(u[-1][0] - v[-1][0], diff)),
                        ]
                    )
                rows.append([lim, a, b, diff, points, Q[0][-1], masks])
            out.append([mode, rows])

    old = I.dps
    try:
        I.dps = 48
        links.run(times, inputs, visit)
    finally:
        I.dps = old
    return out
