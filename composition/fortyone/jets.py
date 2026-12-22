"""Fourth differences on dense and disjoint quadruples."""

from ..thirtynine.common import get, past
from functools import cache


def run(times, inputs):
    edges = past(34, "optics")["jets"]
    endpoints = tuple(sorted(x for e in edges for x in e))

    @cache
    def solve(code, paid=False):
        def answer(x):
            return sum(x & m == m for m in code) % 2

        assert all(answer(x) != answer(y) for x, y in edges)
        ones = {x for x in endpoints if answer(x)}
        active = [1 << i for i in range(10) if any(t >> i & 1 for t in code)]

        if paid:
            active.append(1 << 10)

        @cache
        def ask(G):
            if ones.isdisjoint(G) or ones.issuperset(G):
                return (0, 0)
            return min(
                (len(G) + sum(ask(t)[0] for t in V), b)
                for b in active
                if all(V := [tuple(x for x in G if bool(x & b) == z) for z in [0, 1]])
            )

        if paid:
            return tuple(
                [
                    len(endpoints)
                    + sum(
                        ask(tuple(x for x in endpoints if bool(x & b) == v))[0]
                        for v in (0, 1)
                    )
                    for b in active
                ]
            )
        return ask(endpoints)

    out = []
    for code, z, extras, pairs in get("jets"):
        extra = []
        for m in range(1, 1024):
            if (
                m.bit_count() == 2
                and m not in code
                and all((x & m == m) == (y & m == m) for x, y in edges)
            ):
                extra.append([*solve(tuple(code) + (m,)), m])

        single = {m: r for r, _, m in extra}
        red = {tuple(sorted((a, b))) for p, a, b, _, r in pairs if r}
        dense = sorted({x for p in red for x in p}) or [96, 160, 288, 544]
        assert set(dense) <= set(single)
        rows = []
        for m in sorted(set(single) - set(dense)):
            terms = dense + [m]
            readings = []
            for i in range(32):
                q = tuple(t for j, t in enumerate(terms) if (i >> j) & 1)
                blocks = solve(tuple(code) + q, True)
                readings.append([solve(tuple(code) + q)[0], *blocks])
            # Compare only the compulsory roots present in every subset.
            roots = [j for j in range(11) if j == 10 or any(t >> j & 1 for t in code)]
            by = []
            for i, v in enumerate(readings):
                mask = code + [t for j, t in enumerate(terms) if i >> j & 1]
                pos = [j for j in range(11) if j == 10 or any(t >> j & 1 for t in mask)]
                by.append([v[0]] + [v[1 + pos.index(j)] for j in roots])
            for j in range(5):
                for i in range(32):
                    if i >> j & 1:
                        by[i] = [a - b for a, b in zip(by[i], by[i ^ (1 << j)])]
            rows.append([m, roots, by[15], by[31], by])
        # Exact OR quotient of all subsets of the redundant terms.
        from functools import reduce
        from operator import or_

        start = reduce(or_, code)
        reps = {start: ((), 1)}
        for m in sorted(single):
            assert all(x & m != m for x in endpoints)
            for mask, (q, n) in list(reps.items()):
                key = mask | m
                w, k = reps.get(key, (q + (m,), 0))
                reps[key] = (w, n + k)
        assert sum(n for q, n in reps.values()) == 2 ** len(single)
        prices = []
        for mask, (q, n) in sorted(reps.items()):
            v = solve(tuple(code) + q, True)
            pos = [j for j in range(11) if j == 10 or mask >> j & 1]
            prices.append(
                [
                    mask,
                    q,
                    n,
                    [solve(tuple(code) + q)[0]] + [v[pos.index(j)] for j in roots],
                ]
            )
        out.append([dense, rows, prices])
    return out
