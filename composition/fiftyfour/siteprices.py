"""Price every root and both graph colours before scheduling site protection."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fortythree.harmonics import coloring, signals
from .common import old, past

DATES = (33, 41, 34, 42, 36, 44)


def analyze(domain, *_):
    roots = past(47, "harmonics")
    keys = sorted({x for x, i, j in domain})
    index = {x: i for i, x in enumerate(keys)}
    edges = sorted({(i, j) for _, i, j in domain})
    masks = [sum(1 << index[x] for x, u, v in domain if (u, v) == e) for e in edges]

    @cache
    def cost(mask):
        return coloring(tuple(e for i, e in enumerate(edges) if mask >> i & 1))[0]

    @cache
    def price(X):
        return cost(sum(1 << i for i, v in enumerate(masks) if v & X))

    columns = [sum((x >> j & 1) << i for i, x in enumerate(keys)) for j in range(64)]
    allowed = {}
    shape = []
    for k, (A, B, R, t, extra, _) in enumerate(roots):
        orig = {j for j in range(64) if t >> j & 1}
        first = 7 if k % 2 == 0 else 40
        i, j = sorted(orig - {first})
        assert j == i + 8 and i in (33, 34, 36)
        shape.append([first, i, j])
        c = sum(
            (((x & R).bit_count() ^ (x & A == A) ^ (x & B == B)) & 1) << u
            for u, x in enumerate(keys)
        )
        for a, b in combinations(extra, 2):
            trials = []
            for keep in (j, i, first):
                X = c ^ columns[a] ^ columns[b] ^ columns[keep]
                trials.append([price(X), price(~X)])
            if min(map(max, trials)) <= 14:
                allowed.setdefault((a, b), {})[k] = trials
    winners = []
    profiles = {}
    for q, G in sorted(allowed.items()):
        if len(G) != 12:
            continue
        prices = tuple(tuple(tuple(w) for w in G[k]) for k in range(12))
        assert all(max(v) <= 14 for row in prices for v in row)
        winners.append([q, profiles.setdefault(prices, len(profiles))])
    assert [list(p) for p, j in winners] == [w for w, j in old("backup")["index"]]
    return {
        "roots": shape,
        "count": cost.cache_info().currsize,
        "index": winners,
        "prices": list(profiles),
        "types": sorted(Counter(j for q, j in winners).items()),
    }


def run(times, inputs):
    return signals(analyze)
