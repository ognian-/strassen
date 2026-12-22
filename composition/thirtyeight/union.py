"""Minimize internal edge obstructions while allowing all target partitions."""

from .common import get
from ..thirtythree import union
from ..thirty.union import maximal
from functools import cache, partial
from itertools import combinations


def check(rows, arrivals, groups, graph, domain, allowed, cover):
    result = []
    for j, (core, empty, *rest) in rows:
        assert empty
        skip = tuple(
            (v, 1, i, z)
            for v in core
            for i, (z, _) in enumerate(arrivals[v])
            if z not in core
        ) + tuple(
            (v, 0, i, z)
            for v in core
            for i, (z, _) in enumerate(domain(v)[4])
            if z not in core
        )
        info = {v: allowed(v, tuple(core), skip) for v in core}
        low = {v: len(cover(*info[v])) for v in core}
        cap = sum(len(groups[v]) for v in core) - 1
        edges = [(v, w, k) for v in core for w in core for k in domain(v)[5].get(w, ())]
        assert all(core.index(a) < core.index(b) for a, b, k in edges)

        @cache
        def preimage(v, w, k, packets):
            masks, idx, *_ = domain(v)
            wi = domain(w)[1]
            return maximal(
                sum(((p >> wi[m | 1 << k]) & 4095) << idx[m] for m in masks)
                for p in packets
            )

        def trial(E):
            def scan(i, left, chosen):
                if i < 0:
                    return [[v, g] for v, g in chosen.items()]
                v = core[i]
                menu, need = info[v]
                for a, w, k in E:
                    if a != v:
                        continue
                    p = preimage(a, w, k, chosen[w])
                    menu = maximal(x & y for x in menu for y in p)
                for n in range(
                    low[v], 1 + min(len(menu), left - sum(low[z] for z in core[:i]))
                ):
                    for g in combinations(menu, n):
                        if all(any(not z & ~x for x in g) for z in need):
                            h = scan(i - 1, left - n, {v: g, **chosen})
                            if h:
                                return h

            return scan(len(core) - 1, cap, {})

        counts = []
        for n in range(len(edges) + 1):
            fail = []
            k = 0
            for E in combinations(edges, n):
                k += 1
                if not trial(E):
                    fail.append(E)
            counts.append([n, k, len(fail)])
            if fail:
                break
        assert fail
        # All target partitions vary freely. Keep deletion witnesses and
        # also test dropping each such edge from the full internal graph.
        cut = fail[0]
        drops = [
            [
                e,
                trial(tuple(t for t in cut if t != e)),
                trial(tuple(t for t in edges if t != e)),
            ]
            for e in cut
        ]
        assert all(q for e, q, r in drops)
        result.append(
            [j, core, cap, [low[v] for v in core], edges, counts, fail, drops]
        )
    return result


def run(times, inputs):
    z = get("union")
    out = union.run(times, inputs, [partial(check, t) for _, _, t in z])
    return [[t["control"], t["records"]] for t in out]
