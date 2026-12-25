"""Locally enumerate every subset of 261 source tags, including all outages."""

from collections import Counter
from time import perf_counter

from ._components import pieces, rec, subset, sweep
from ._rdic import Catalogue, paint
from .rdic import SPECIAL


def solve(src, g, mx, rank):
    vals = []
    savings = Counter()
    cuts = Counter()
    for ss in subset(g):
        v, rows, S = rec(src, g, ss, rank)
        k, ties = sweep(v, rows, S)
        hist = Counter(z for A, i, z in rows)
        savings[min(hist, default=0)] += 1
        stats = [len(rows), sum(x > 434 for x in S), sum(x >= 434 for x in S)]
        cuts[tuple(stats[1:])] += 1
        record = [ss, len(v.base), v.extra, v.bill, stats, k, sorted(hist.items())]
        if tuple(g) == SPECIAL:
            record.append(ties)
        vals.append(record)
    return {
        "group": g,
        "maximal": mx,
        "addresses": len(src.use),
        "cases": vals,
        "best": sorted(savings.items()),
        "prefixes": sorted(cuts.items()),
    }


def run(times, inputs):
    paint.cache_clear()
    cat = Catalogue(times)
    groups = []
    for src, g, mx, rank in pieces(cat):
        t = perf_counter()
        groups.append(solve(src, g, mx, rank))
        times[str(g[0])] = perf_counter() - t
    assert {i for G in groups for i in G["group"]} == cat.active.keys()
    return {
        "groups": groups,
        "active": len(cat.active),
        "total": len(cat.hist),
        "cache": paint.cache_info()[:2],
    }
