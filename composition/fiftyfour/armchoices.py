"""Exact edit antichains, every live bit and every cap, including both conventions at 199."""

from collections import Counter

from ._armbook import Repairs, domination, indices, sources
from .common import old


def run(times, inputs):
    p = Repairs()
    masks = {}
    sets = {}
    ladders = {}
    histories = []
    historic = old("editsets")
    prior = old("unmarked")
    patterns = Counter()

    def code(rows):
        r = tuple(tuple(masks.setdefault(x, len(masks)) for x in row) for row in rows)
        v = tuple(sets.setdefault(J, len(sets)) for J in r)
        return ladders.setdefault(v, len(ladders))

    for i, I in enumerate(sources()):
        force, w, Y, live = p.source(I)
        data = []
        seq = p.book(force, w, Y)
        if i < 16:
            for b, R in enumerate(historic[i]):
                assert set(seq[1][b]) == {p.pack(map(tuple, z)) for z, *_ in (R or [])}
        if i >= 22:
            for f in [0, 1]:
                for b, S, _ in prior[2 * (i - 22) + f]:
                    v = seq[f][b - 1010]
                    assert (min(map(int.bit_count, v)) if v else None) == (
                        len(S[1]) if S else None
                    )
        for e in [-1, *indices(live)]:
            W = Y ^ (1 << e) if e >= 0 else Y
            R = p.book(force, w, W)
            data.append([e, *map(code, R)])
            for f, L in enumerate(R):
                for b, (F, G) in enumerate(zip(L, seq[f], strict=True), 1010):
                    assert bool(F) == bool(G)
                    if F:
                        x = min(map(int.bit_count, F))
                        y = min(map(int.bit_count, G))
                        assert abs(x - y) <= 1
                        patterns[f, b, x - y] += 1
        histories.append([I, data])
    return {
        "addresses": p.addresses,
        "domination": domination(p.p),
        "masks": [list(indices(x)) for x in masks],
        "families": list(sets),
        "ladders": list(ladders),
        "sources": histories,
        "counts": sorted(patterns.items()),
        "types": p.prices.cache_info().currsize,
    }
