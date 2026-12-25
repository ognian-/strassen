"""Common height pairs after permuting physical outputs."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement

from ..fortyeight.matrix import run as census
from ..fortyeight.walsh import census as walsh


def run(times, inputs, inspect_prices=None):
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
        indexed = {}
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
            if inspect_prices is not None:
                indexed[p, q] = tuple(a[h] + b[h] - z for h in hubs)
            decisions[tuple(h for h in hubs if a[h] + b[h] == z)] += 1
        from .common import cover

        if inspect_prices is not None:
            return inspect_prices(hubs, indexed, heights)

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

        # Unit price for Walsh, variable price r on the matrix workload.
        from fractions import Fraction as F

        bag = Counter()
        for S, n in vectors.items():
            for T, m in matrix.items():
                bag[S, T] += n * m
        cuts = {F(0)}
        for S, T in bag:
            for j in range(len(hubs)):
                for k in range(j):
                    if T[j] != T[k]:
                        v = F(S[k] - S[j], T[j] - T[k])
                        if v > 0 and all(
                            S[j] + v * T[j] <= a + v * b for a, b in zip(S, T)
                        ):
                            cuts.add(v)
        cuts = sorted(cuts)
        out = []
        for i, v in enumerate(cuts):
            for point, r in (
                (True, v),
                (False, (v + cuts[i + 1]) / 2 if i + 1 < len(cuts) else v + 1),
            ):
                menu = Counter()
                for (S, T), w in bag.items():
                    y = [r.denominator * a + r.numerator * b for a, b in zip(S, T)]
                    menu[tuple(h for h, k in zip(hubs, y) if k == min(y))] += w
                minimal = cover(menu)
                out.append(
                    [
                        str(v),
                        point,
                        minimal,
                        (len(minimal) - 1).bit_length(),
                        sum(menu.values()),
                        sum(v for G, v in menu.items() if (1, 2) not in G),
                        sorted(set.intersection(*map(set, menu))),
                    ]
                )
        return {
            "base": cover(decisions),
            "matrix": cover(union),
            "profiles": len(bag),
            "intervals": out,
        }

    return walsh(times, inputs, score)
