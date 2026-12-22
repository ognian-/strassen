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
        from itertools import combinations

        single = {m: r for r, _, m in extra}
        red = {tuple(sorted((a, b))) for p, a, b, _, r in pairs if r}
        rows = []
        for t in combinations(sorted(single), 4):
            overlap = len(red.intersection(combinations(t, 2)))
            if overlap < 3 and not all(not (a & b) for a, b in combinations(t, 2)):
                continue
            bills = []
            for extra10 in [False, True]:
                z = [
                    sum(solve(tuple(code) + q, extra10)[0] for q in combinations(t, j))
                    for j in range(5)
                ]
                bills.append([sum((-1) ** i * v for i, v in enumerate(z)), z])
            rows.append([t, overlap, bills])
        out.append(rows)
    return out
