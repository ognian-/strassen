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

    from ..fortyone.common import get as control

    for (step, _, _, left), _, _, _, old in control("joins"):
        rare = min(old, key=lambda t: t[1])
        tree = rare[2][1]
        # Pin the complete root child with more configurations in the
        # previous panel. Keep its exact joint assignment.
        fixed_side = max(
            [left, sorted(set(children) - set(left))],
            key=lambda g: len(solve(tuple(sorted(g)))),
        )
        other = sorted(set(children) - set(fixed_side))

        def recover(part):
            if len(part) == 1:
                return states[part[0]]
            m = sum(part)
            u = max(
                (t for t in tree + part if t & m == t and t != m), key=int.bit_count
            )
            return f.join(
                recover([t for t in part if t & u]),
                recover([t for t in part if not t & u]),
            )[0]

        state = recover(fixed_side)
        L = {state: solve(tuple(sorted(fixed_side)))[state]}
        R = solve(tuple(other))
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
                [step, rare[0], fixed_side, len(solve(tuple(sorted(fixed_side))))],
                len(L),
                len(R),
                read.cache_info().currsize,
                [[a, n, witnesses[a]] for a, n in sorted(totals.items())],
            ]
        )
    return out


def run(times, inputs):
    return named(panel)
