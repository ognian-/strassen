"""Partial sums occupy storage from first production through last delivery."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement

from ..fortyeight.matrix import run as census
from ..fortyeight.walsh import census as walsh


@cache
def stream(outputs, width):
    N = len(outputs)

    @cache
    def support(mask):
        v = 0
        for i, x in enumerate(outputs):
            if mask >> i & 1:
                v |= x
        return v

    full = (1 << N) - 1

    @cache
    def solve(mask):
        if not mask:
            return 0, ()
        left = (N - mask.bit_count()) % width
        active = support(mask) & support(mask ^ full)
        now = active.bit_count() + min(width - left, mask.bit_count())
        return min(
            (max(now, y), (x, *seq))
            for i, x in enumerate(outputs)
            if mask >> i & 1
            for y, seq in [solve(mask ^ (1 << i))]
        )

    return solve(full)


def run(times, inputs):
    live = {}
    heights = {}
    hubs = list(combinations_with_replacement(range(4), 2))

    def inspect(key, single, boxes, cand, corrections):
        terms = tuple(
            sorted([t[2] for t in boxes] + [1 << (i % 4) for i, d in corrections if d])
        )
        sig = key, single
        if sig not in heights:
            heights[sig] = dict.fromkeys(hubs, 10**6)
        for width in (1, 2):
            peak, word = stream(terms, width)
            item = [peak, *cand[:2], word, boxes, cand[3], corrections]
            if (sig, width) not in live or live[sig, width] > item:
                live[sig, width] = item
        if single:
            return
        for pair in hubs:
            total = sum(
                min(cost(t, h) for h in pair) - min(cost(t, h) for h in range(4))
                for t in terms
            )
            heights[sig][pair] = min(heights[sig][pair], total + cand[0])

    @cache
    def cost(t, h):
        return sum(abs(h - j) for j in range(4) if t >> j & 1)

    census(times, inputs, inspect)

    def score(pairs, triples, factors):
        from itertools import permutations, product

        hist = Counter()
        for p, q in product(permutations(range(4)), repeat=2):

            def prices(g):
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
            for (key, single), c in heights.items():
                if single:
                    continue
                free = sum(min(z.values()) for z in (a, b, c))
                best = min(a[h] + b[h] + c[h] for h in hubs)
                one = min(a[h] + b[h] + c[h] for h in hubs if h[0] == h[1])
                hist[best - free, one - free] += 1
        return sorted(hist.items())

    return {"live": sorted(live.items()), "tariffs": walsh(times, inputs, score)}
