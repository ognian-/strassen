"""Lift the fixed progressions and add the finite first-arrival exceptions."""

from math import gcd, lcm

from ..fortysix.rival import classes, graph, word
from .common import get


def events(s, L, R, special):
    out = {}

    def add(x, y, a, b):
        key = x // 6 % L, y // 6 % R, a, b
        out[key] = min(out.get(key, 10**40), max(x, y) + 1)

    for x, y, a, b, d, e in classes(s):
        n = lcm(6 * L // gcd(d, 6 * L), 6 * R // gcd(e, 6 * R))
        while word(x, s, 11)[1] == 1:
            x += d
            y += e
        for j in range(n):
            add(x + j * d, y + j * e, a, b)
    for x, y, a, b, *_ in special:
        add(x, y, a, b)
    return sorted(out.items())


def run(times, inputs):
    data = get("rival")["data"]
    rows = []
    for L, R in ((3, 9), (9, 9), (3, 27), (9, 27), (27, 9), (3, 81), (27, 81)):
        E = [events(s, L, R, z[1]) for s, z in zip((-1, 1), data)]
        if (L, R) == (3, 9):
            assert all([[list(k), v] for k, v in e] == z[0] for e, z in zip(E, data))
        cuts = sorted({t for e in E for k, t in e})

        def evaluate(c):
            A, B = [graph(e, c, range(25), range(23)) for e in E]
            return [
                [
                    len(set(g.values())),
                    len(g),
                    len(x),
                    [(i, j) for i, j in x if i in h and j in h and h[i] != h[j]],
                ]
                for (g, x), (h, y) in [(A, B), (B, A)]
            ]

        final = evaluate(cuts[-1])
        start = None
        if all(r[-1] for r in final):
            # A fixed edge survives from the first time its two copies
            # and both opposite vertices exist, by monotonicity.
            starts = []
            for j, r in enumerate(final):

                def first(v):
                    return min(
                        t for (a, b, c, d), t in E[1 - j] if v in [(0, a, c), (1, b, d)]
                    )

                cand = []
                for x, y in r[-1]:
                    edge = dict(E[j])[x[1], y[1], x[2], y[2]]
                    cand.append([max(edge, first(x), first(y)), x, y])
                starts.append(min(cand))
            start = starts
            assert all(t[-1] for t in evaluate(max(t[0] for t in start)))
        rows.append([L, R, list(map(len, E)), cuts[-1], final, start])
    return rows
