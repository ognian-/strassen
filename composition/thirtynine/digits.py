"""Which purchasing symmetries lift to the signed physical system?"""

from itertools import permutations, product
from .common import get, past
from ..thirtyfive.digits import system


def refine(clauses, groups):
    price, n, rows = system(clauses, groups)
    graph = [[] for _ in range(n + len(rows))]
    colors = [int(i < price) for i in range(n)]
    for j, (b, x, y) in enumerate(rows):
        colors.append(2 if j < 429 else 3 if j < len(clauses) else 4 if b == 0 else 5)
        for sign, t in enumerate((x, y)):
            for a in t:
                graph[n + j].append((sign, a))
                graph[a].append((sign, n + j))
    while True:
        index = {}
        nxt = []
        for color, adj in zip(colors, graph):
            key = color, tuple(sorted((s, colors[i]) for s, i in adj))
            nxt.append(index.setdefault(key, len(index)))
        if len(set(colors)) == len(index):
            break
        colors = nxt
    return colors[n + 429 : n + len(clauses)]


def run(times, inputs):
    S = sorted(set.intersection(*(set(q["separate"][0]) for q in past(30, "digits"))))
    panels = past(34, "digits")
    out = []
    for (e, ref, cs, h), record in zip(past(37, "digits"), get("digits"), strict=True):
        hits = record["hits"]
        L, R = [sorted(set(z)) for z in zip(*hits)]
        assert set(product(L, R)) == set(map(tuple, hits))
        # Filter within-arm permutations on the actual master cuts,
        # fixing unpurchased alternatives.
        cuts = sorted(sorted(z[1]) for z in cs)
        maps = []
        for u, v in product(permutations(L), permutations(R)):
            g = dict(zip(L + R, u + v))
            if sorted(sorted(g.get(i, i) for i in z) for z in cuts) == cuts:
                maps.append([u, v])
        layouts = []
        for j in range(360, 400, 2):
            c = refine(S + e, panels[0]["rows"][j][0])
            orbits = [sorted(c[i] for i in t) for t in hits]
            layouts.append([j, c, len(set(map(tuple, orbits)))])
        witness = []
        for panel in panels:
            groups, flag, values = panel["rows"][362]
            limit, price, a, arms, banks = values[2]
            assert limit == 19 and price == 85 and not flag
            assert price == a.bit_count() + sum(x.bit_count() for x in banks)
            assert all(a.bit_count() + x.bit_count() <= 19 for x in arms)
            chosen = a + sum(x << (132 + 132 * i) for i, x in enumerate(arms))
            assert all(chosen & x for x in S)
            witness.append([t for t in hits if all(chosen & e[i] for i in t)])
        out.append(
            dict(
                hits=hits,
                cuts=cuts,
                permutations=maps,
                layouts=layouts,
                witness=witness,
            )
        )
    return out
