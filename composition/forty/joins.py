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
    from .common import get

    for step, _, _, _, old in get("joins"):
        rare = min(old, key=lambda t: t[1])
        tree = rare[2][1]
        order = [children[i * step % 18] for i in range(18)]
        # On each side take the first member of the first cherry
        # of a rare-answer representative and exchange them.
        moved = []
        for start in [0, 9]:
            group = order[start : start + 9]
            pair = next(
                g
                for g in tree
                if sum(x & g == x for x in group) == 2 and not g & ~sum(group)
            )
            j = next(j for j in range(start, start + 9) if order[j] & pair)
            moved.append(j)
        i, j = moved
        order[i], order[j] = order[j], order[i]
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
                [step, rare[0], moved, order[:9]],
                len(L),
                len(R),
                read.cache_info().currsize,
                [[a, n, witnesses[a]] for a, n in sorted(totals.items())],
            ]
        )
    return out


def run(times, inputs):
    return named(panel)
