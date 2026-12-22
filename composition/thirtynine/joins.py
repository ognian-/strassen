"""Exact Fitch joins under fixed bipartitions of the named eighteen children."""

from ..thirtythree.stems import named
from functools import cache
from collections import Counter


def panel(children, fixed, states, f, cut, ban, must, keys):
    @cache
    def solve(ids):
        if len(ids) == 1:
            return {states[ids[0]]: [1, []]}
        mask = sum(ids)
        if mask in ban:
            return {}
        pool = {}
        for i in range(1, 1 << len(ids), 2):
            if i == (1 << len(ids)) - 1:
                continue
            u, v = [
                tuple(t for j, t in enumerate(ids) if i >> j & 1 == a) for a in (0, 1)
            ]
            for x, (a, s) in solve(u).items():
                for y, (b, t) in solve(v).items():
                    z = f.join(x, y)[0]
                    if z not in pool:
                        pool[z] = [0, s + t + [mask]]
                    pool[z][0] += a * b
        return pool

    out = []
    assert len(children) == 18
    for step in (1, 5, 7):
        order = [children[i * step % 18] for i in range(18)]
        L, R = [solve(tuple(sorted(g))) for g in (order[:9], order[9:])]
        totals = Counter()
        witnesses = {}

        @cache
        def read(v):
            prices = [
                p + f.empty(v & x).bit_count() - f.empty(x).bit_count()
                for p, x in map(keys.get, range(1, 19))
            ]
            return tuple(i for i, p in enumerate(prices, 1) if p == min(prices)), prices

        for x, (a, s) in L.items():
            for y, (b, t) in R.items():
                answer, prices = read(f.join(x, y)[0])
                totals[answer] += a * b
                if answer not in witnesses:
                    tree = s + t + [cut]
                    assert must <= fixed | set(tree) and len(fixed | set(tree)) == 94
                    witnesses[answer] = [prices, tree]
        assert sum(totals.values()) == sum(a for a, s in L.values()) * sum(
            a for a, s in R.values()
        )
        out.append(
            [
                step,
                len(L),
                len(R),
                read.cache_info().currsize,
                [[a, n, witnesses[a]] for a, n in sorted(totals.items())],
            ]
        )
    return out


def run(times, inputs):
    return named(panel)
