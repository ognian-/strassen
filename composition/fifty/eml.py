"""Common optimal words before a single readiness read."""

from functools import cache

from ..fortysix.compiler import graph, plan
from .common import past


def run(times, inputs):
    p = plan(past(45, "third")["cases"][1874][1:])
    _full, L, E, V = graph(p)
    start = (139481604498626969600, 139481604498634309632)

    def good(m):
        return {
            i: y
            for i, y in E(m)
            if V(y)[2] + sum(max(0, len(L(m)) - k) for k in (14, 15)) == V(m)[2]
        }

    @cache
    def solve(x, y):
        a, b = good(x), good(y)
        return min(
            (
                (-1 + solve(a[j], b[j])[0], (j, *solve(a[j], b[j])[1]))
                for j in a.keys() & b.keys()
            ),
            default=(0, ()),
        )

    def certificate(x, y):
        mark = sorted(dict(E(x)).keys() ^ dict(E(y)).keys())

        def follow(m):
            P = []
            while m:
                a = good(m)
                j = min(a)
                m = a[j]
                P.append(j)
            return P

        return [[x, y], mark, [V(x)[2], V(y)[2]], follow(x), follow(y)]

    words = []
    for j in sorted(set.intersection(*(set(good(x)) for x in start))):
        u, v = [good(x)[j] for x in start]
        for k in sorted(good(u).keys() & good(v).keys()):
            words.append([[j, k], certificate(good(u)[k], good(v)[k])])
    n, path = solve(*start)
    x, y = start
    for j in path:
        x, y = good(x)[j], good(y)[j]
    return {
        "start": certificate(*start),
        "words": words,
        "limit": [-n, path, certificate(x, y)],
        "states": solve.cache_info().currsize,
    }
