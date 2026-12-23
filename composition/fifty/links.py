"""All bridge costs by prefix and suffix. Include returning over the new edge."""

from collections import defaultdict
from functools import cache
from itertools import combinations

from ..fortyeight.links import I, links, past, routes, word
from ..fortythree.links import suffix


def analyze(orig, seed, G, ext):
    orders = {v[1] for v in orig}
    b = routes(orig, orig - seed, G, ext)[0][2][0][0]

    @cache
    def edge(x, y):
        m = 1 | 1 << (1 + suffix(x, y) % 3)
        return (m, 1) if x[0] != y[0] else (1, m)

    @cache
    def cost(mask):
        if mask == 15:
            return ext[0][2][0][0]
        pts = [
            p for i, p in enumerate([(0, 0), (1, 0), (1, 2), (0, 2)]) if mask >> i & 1
        ]

        def dist(a, b):
            z = I.sqrt((2 + sum(a)) * (2 + sum(b))) - sum(
                I.sqrt((2 * i + 1) * (2 * j + 1)) / 2 for i, j in zip(a, b)
            )
            return I.log(z + I.sqrt(z * z - 1))

        if len(pts) < 2:
            return 0
        return int(
            (
                10**12
                * sum(dist(x, y) for x, y in combinations(pts, 2))
                / (2 if len(pts) == 3 else 1)
            ).a
        )

    def walk(start, limit, prefix):
        Q = [
            (x, frozenset() if prefix else frozenset([b]), 1, 1) for x in sorted(start)
        ]
        seen = defaultdict(set)
        done = defaultdict(set)
        for x, S, u, v in Q:
            if (u, v) in seen[x, S]:
                continue
            seen[x, S].add((u, v))
            if prefix:
                done[x].add((u, v))
            elif x in orig - seed:
                done[0].add((u, v))
                continue
            for y in G[x]:
                R = S if y[1] in orders else S | {y[1]}
                if len(R) > limit:
                    continue
                a, c = edge(x, y)
                Q.append((y, R, u | a, v | c))
        return done

    A = walk(seed, 0, True)
    options = []
    for x in A:
        for y in G:
            if y[1] == b:
                d = sum(
                    word(y).index(i) > word(y).index(j)
                    for i, j in combinations(word(x), 2)
                ) + (x[0] != y[0])
                options.append((d, x, y))
    output = []
    for limit in [2, 3, 4]:

        @cache
        def tail(y, *, limit=limit):
            return walk([y], limit, False)[0]

        fees = defaultdict(dict)
        for d, x, y in sorted(options):
            a, c = edge(x, y)
            r, t = edge(y, x)
            for k, Z in enumerate([tail(y), tail(x)]):
                for i, j in A[x]:
                    for u, v in Z:
                        p = cost(i | u | a | (r if k else 0))
                        q = cost(j | v | c | (t if k else 0))
                        for mode, z in enumerate([p + 2 * q, 2 * p + q]):
                            row = [z, x, y, [i, j], [u, v], k]
                            for reuse in range(k, 2):
                                D = fees[mode, reuse]
                                if d not in D or row < D[d]:
                                    D[d] = row
        for key, D in sorted(fees.items()):
            output.append(
                [
                    limit,
                    *key,
                    [
                        [d, *v]
                        for d, v in sorted(D.items())
                        if all(v[0] < w[0] for t, w in D.items() if t < d)
                    ],
                ]
            )
        tail.cache_clear()
    return [len(options), output]


def run(times, inputs):
    out = []

    def visit(orig, seed, G, mode):
        if orig and orig != seed:
            out.append(
                [mode, analyze(orig, seed, G, past(43, "diameter")["extensions"])]
            )

    prev = I.dps
    try:
        I.dps = 48
        links.run(times, inputs, visit)
    finally:
        I.dps = prev
    return out
