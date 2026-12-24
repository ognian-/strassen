"""Recover after two removals and any two unused linear insertions."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..fortyfive.harmonics import coloring, signals
from .common import cover, past


def analyze(g, *_):
    bins = defaultdict(set)
    for x, i, j in g:
        bins[i, j].add(x)
    sources = past(47, "harmonics")
    X = sorted({x for x, i, j in g})
    occ = [
        (edge, sum(1 << j for j, x in enumerate(X) if x in t))
        for edge, t in sorted(bins.items())
    ]
    bits = [sum(1 << j for j, x in enumerate(X) if x >> i & 1) for i in range(64)]

    @cache
    def score(E):
        return coloring(E)[0]

    logs = []
    for a, b, r, t, js, _ in sources:
        C = sum(
            1 << i
            for i, x in enumerate(X)
            if ((x & r).bit_count() ^ (x & a == a) ^ (x & b == b)) & 1
        )
        options = {}
        for d in combinations([i for i in range(64) if t >> i & 1], 2):
            h = C ^ bits[(t ^ (1 << d[0]) ^ (1 << d[1])).bit_length() - 1]
            for i, j in combinations(js, 2):
                v = h ^ bits[i] ^ bits[j]
                costs = tuple(score(tuple(e for e, m in occ if m & w)) for w in (v, ~v))
                if max(costs) <= 14:
                    options[d, (i, j)] = costs
        logs.append(options)
    dates = sorted({i for g in logs for d, _ in g for i in d})
    trials = []
    for sel in combinations(dates, 2):
        G = [
            [(i, d[1 - d.index(i)], p) for d, p in moves for i in sel if i in d]
            for moves in logs
        ]
        if all(G):

            def price(groups, sel=sel):
                modes = []
                for i in sel:
                    L = [
                        [(k, p) for j, k, p in rows if i == j]
                        for rows in groups
                        if any(j == i for j, k, p in rows)
                    ]
                    modes.append(
                        [
                            i,
                            len(L),
                            cover([{k for k, p in e} for e in L]),
                            cover([{p for k, p in e} for e in L]),
                        ]
                    )
                return modes

            # Query one two-bit menu entry containing both the second date and the inserts.
            # Remove exact duplicate obligations before searching one representative per root.
            by = defaultdict(list)
            for i, L in enumerate(G):
                for k, v, w in L:
                    by[k, v, w].append(i)
            masks = {}
            for key, ids in by.items():
                m = sum(1 << a for a in ids)
                masks.setdefault(m, key)
            covers = cover([{m for m in masks if m >> j & 1} for j in range(len(G))])
            trials.append([sel, price(G), [masks[m] for m in covers]])
    uniform = set.intersection(*[{p for d, p in g} for g in logs])
    counts = Counter(p for g in logs for p in {p for _, p in g})
    return {
        "graphs": score.cache_info().currsize,
        "choices": [sorted(Counter(d for d, p in v).items()) for v in logs],
        "trials": trials,
        "uniform": sorted(uniform),
        "insertions": sorted(Counter(counts.values()).items()),
    }


def run(times, inputs):
    return signals(analyze)
