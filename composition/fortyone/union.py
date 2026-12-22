"""Restore the entire exterior. Count rerouted incoming packets."""

from ..thirtynine.common import get
from ..thirtythree import union
from ..thirty.union import maximal
from functools import cache, partial
from itertools import combinations


def check(rows, arrivals, groups, graph, domain, allowed, cover, destinations):
    result = []
    for j, core, cap, _, edges, _, fail, drops in rows:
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

        cap = sum(len(groups[v]) for v in core)
        outside = {
            v: [
                (groups[v].index(destinations[v][i]), domain(v)[2](packet))
                for i, (src, packet) in enumerate(arrivals[v])
                if src not in core
            ]
            for v in core
        }

        @cache
        def redirect(v, g):
            # Hosts are interchangeable until assigned old destinations.
            from itertools import permutations

            old = range(max(len(g), len(groups[v])))
            return min(
                (
                    sum(
                        not any(z == a and not m & ~b for z, b in zip(ids, g))
                        for a, m in outside[v]
                    ),
                    ids,
                )
                for ids in permutations(old, len(g))
            )

        active = {v: allowed(v, tuple(core)) for v in core}
        out = []
        for split in sorted(set(b for a, b, k in edges)):
            visited = [0, 0]
            best = None

            def scan(i, left, chosen, fee):
                nonlocal best
                visited[0] += 1
                if best and best[0] <= fee:
                    return
                if i < 0:
                    visited[1] += 1
                    best = [fee, [[v, g, redirect(v, g)] for v, g in chosen.items()]]
                    return
                v = core[i]
                menu, need = active[v]
                for a, w, k in edges:
                    if a == v:
                        opts = preimage(a, w, k, chosen[w])
                        menu = maximal(x & y for x in menu for y in opts)
                for n in range(
                    low[v] + int(v == split),
                    1
                    + min(
                        len(menu),
                        left - sum(low[z] + int(z == split) for z in core[:i]),
                    ),
                ):
                    for g in combinations(menu, n):
                        if all(any(not z & ~x for x in g) for z in need):
                            scan(
                                i - 1,
                                left - n,
                                {v: g, **chosen},
                                fee + redirect(v, g)[0],
                            )

            scan(len(core) - 1, cap, {}, 0)
            out.append([split, visited, best])
        result.append([j, core, cap, [len(outside[v]) for v in core], out])
    return result


def run(times, inputs):
    z = get("union")
    out = union.run(
        times, inputs, [partial(check, t) for _, t in z], record_destinations=True
    )
    return [t["records"] for t in out]
