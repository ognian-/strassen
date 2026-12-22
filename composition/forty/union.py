"""Minimize fixed exterior tests after reoptimizing every internal edge."""

from ..thirtynine.common import get
from ..thirtythree import union
from ..thirty.union import maximal
from functools import cache, partial
from itertools import combinations


def check(rows, arrivals, groups, graph, domain, allowed, cover):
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

        @cache
        def trial(chks, split):
            E = edges
            active = {
                v: allowed(v, tuple(core), tuple(t for t in skip if t not in chks))
                for v in core
            }

            def scan(i, left, chosen):
                if i < 0:
                    return [[v, g] for v, g in chosen.items()]
                v = core[i]
                menu, need = active[v]
                for a, w, k in E:
                    if a != v:
                        continue
                    p = preimage(a, w, k, chosen[w])
                    menu = maximal(x & y for x in menu for y in p)
                for n in range(
                    low[v] + int(v == split),
                    1 + min(len(menu), left - sum(low[z] for z in core[:i])),
                ):
                    for g in combinations(menu, n):
                        if all(any(not z & ~x for x in g) for z in need):
                            h = scan(i - 1, left - n, {v: g, **chosen})
                            if h:
                                return h

            return scan(len(core) - 1, cap, {})

        cap = sum(len(groups[v]) for v in core)
        splits = sorted({b for a, b, k in edges if trial((), b)})

        def fails(pack):
            return sorted(
                t
                for t in skip
                if t[1] == 0
                and any(
                    not any(not x & ~y for y in domain(t[0])[4][t[2]][1])
                    for x in dict(pack)[t[0]]
                )
            )

        def search(S):
            trail = []

            def visit(checks, remaining):
                for b in S:
                    p = trial(checks, b)
                    if p:
                        break
                else:
                    return checks
                issues = fails(p)
                assert not set(checks) & set(issues)
                trail.append([checks, b, issues, p])
                if remaining:
                    for t in issues:
                        hit = visit(tuple(sorted((*checks, t))), remaining - 1)
                        if hit is not None:
                            return hit

            for k in range(4):
                winner = visit((), k)
                if winner is not None:
                    return [S, winner, trail]
            return [S, None, trail]

        result.append([j, core, search(splits), [search([b]) for b in splits]])
    return result


def run(times, inputs):
    z = get("union")
    out = union.run(times, inputs, [partial(check, t) for _, t in z])
    return [t["records"] for t in out]
