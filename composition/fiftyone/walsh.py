"""Common height pairs after permuting physical outputs."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement

from ..fortyeight.matrix import run as census
from ..fortyeight.walsh import census as walsh


def run(times, inputs):
    live = {}
    heights = {}
    hubs = list(combinations_with_replacement(range(4), 2))

    def inspect(key, single, boxes, cand, corrections):
        terms = tuple(
            sorted([t[2] for t in boxes] + [1 << (i % 4) for i, d in corrections if d])
        )
        if not single:
            G = live.setdefault(key, {})
            G[terms] = min(
                G.get(terms, 10**6),
                cand[0] - sum(min(cost(t, h) for h in range(4)) for t in terms),
            )

    @cache
    def cost(t, h):
        return sum(abs(h - j) for j in range(4) if t >> j & 1)

    census(times, inputs, inspect)

    from itertools import permutations

    for p in permutations(range(4)):
        for key, G in live.items():
            prices = dict.fromkeys(hubs, 10**6)
            for terms, base in G.items():
                L = [sum(1 << p.index(i) for i in p if t >> i & 1) for t in terms]
                for h, k in hubs:
                    prices[h, k] = min(
                        prices[h, k], base + sum(min(cost(t, h), cost(t, k)) for t in L)
                    )
            heights[p, key] = prices

    def score(pairs, triples, factors):
        from itertools import permutations, product

        vectors = Counter()
        decisions = Counter()
        loss = Counter()

        for p, q in product(permutations(range(4)), repeat=2):

            def prices(g, *, p=p, q=q):
                vals = dict.fromkeys(hubs, 10**6)
                for ts, E in g:
                    fee = sum(
                        abs(d) * (1 + abs(p.index(i) - q.index(j))) for i, j, d in E
                    )
                    legs = []
                    for t in ts:
                        x, y = factors[t]
                        L = [p.index(i) for i in p if x[i]] + [
                            q.index(j) for j in q if y[j]
                        ]
                        legs.append([sum(abs(i - h) for i in L) for h in range(4)])
                    for u, v in hubs:
                        vals[u, v] = min(
                            vals[u, v], fee + sum(min(z[u], z[v]) for z in legs)
                        )
                return vals

            a, b = prices(pairs), prices(triples)
            z = min(a[h] + b[h] for h in hubs)
            loss[z - min(a.values()) - min(b.values())] += 1
            vectors[tuple(a[h] + b[h] - z for h in hubs)] += 1
            decisions[tuple(h for h in hubs if a[h] + b[h] == z)] += 1
        from .common import cover

        union = Counter(
            tuple(h for h in hubs if z[h] == min(z.values())) for z in heights.values()
        )
        both = Counter()
        for S, n in decisions.items():
            for T, m in union.items():
                both[tuple(sorted(set(S) & set(T)))] += n * m
        matrix = Counter(
            tuple(t[h] - min(t.values()) for h in hubs) for t in heights.values()
        )
        excess = Counter()
        attaining = Counter()
        for S, n in vectors.items():
            for T, m in matrix.items():
                values = [s + t for s, t in zip(S, T)]
                excess[min(values)] += n * m
                attaining[
                    tuple(h for h, v in zip(hubs, values) if v == min(values))
                ] += n * m
        assert excess[0] + both[()] == sum(excess.values())
        menu = cover(attaining)
        return {
            "excess": excess,
            "menu": menu,
            "bits": (len(menu) - 1).bit_length(),
            "attaining": sorted(attaining.items()),
            "loss": loss,
            "pair": cover(decisions),
            "matrix": cover(union),
            "both": cover(both),
            "impossible": both[()],
            "feasible": cover([t for t in both if t]),
            "families": sorted(decisions.items()),
        }

    return walsh(times, inputs, score)
