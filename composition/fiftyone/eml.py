"""A common optimal action for a whole belief or a paid readiness read."""

from functools import cache

from ..fortysix.compiler import graph, plan
from .common import old, past


def run(times, inputs):
    p = plan(past(45, "third")["cases"][1874][1:])
    _full, L, E, V = graph(p)
    start = old("eml")["start"][0]

    @cache
    def good(m):
        return {
            i: y
            for i, y in E(m)
            if V(y)[2] + sum(max(0, len(L(m)) - k) for k in (14, 15)) == V(m)[2]
        }

    @cache
    def solve(B):
        if len(B) == 1:
            return (0, 0, 0, ())
        choices = []
        for i in sorted(set.intersection(*(set(good(x)) for x in B))):
            a, b, c, t = solve(tuple(good(x)[i] for x in B))
            if a < 999:
                choices.append((a, b, c - 1, ("do", i, t)))
        for i in sorted(set.union(*(set(dict(E(x))) for x in B))):
            P = tuple(x for x in B if i in dict(E(x)))
            Q = tuple(x for x in B if x not in P)
            if not Q:
                continue
            u, v = solve(P), solve(Q)
            if max(u[0], v[0]) < 999:
                choices.append(
                    (
                        1 + max(u[0], v[0]),
                        len(B) + u[1] + v[1],
                        0,
                        ("ask", i, u[3], v[3]),
                    )
                )
        return min(choices, default=(999, 999, 0, ()))

    rows = []
    for d in range(3):
        layer = start
        for _ in range(d):
            layer = sorted({y for x in layer for i, y in E(x) if V(y)[2] < 999})
        for n in range(2, min(len(layer), 7) + 1):
            B = tuple(layer[:n])
            rows.append([B, (n - 1).bit_length(), solve(B)])
    return rows
