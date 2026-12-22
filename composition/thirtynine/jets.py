"""Third read-price differences on redundant and disjoint triples."""

from .common import get, past
from functools import cache


def run(times, inputs):
    edges = past(34, "optics")["jets"]
    endpoints = tuple(sorted(x for e in edges for x in e))

    def solve(code):
        def answer(x):
            return sum(x & m == m for m in code) % 2

        assert all(answer(x) != answer(y) for x, y in edges)
        ones = {x for x in endpoints if answer(x)}
        active = [1 << i for i in range(10) if any(t >> i & 1 for t in code)]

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
                extra.append([*solve(code + [m]), m])
        from itertools import combinations

        solve0 = solve(code)[0]
        single = {m: r for r, _, m in extra}
        two = {tuple(sorted((a, b))): p for p, a, b, _, _ in pairs}
        red = {tuple(sorted((a, b))) for p, a, b, _, r in pairs if r}
        rows = []
        for t in combinations(sorted(single), 3):
            overlap = len(red.intersection(combinations(t, 2)))
            if not overlap and not all(not (a & b) for a, b in combinations(t, 2)):
                continue
            u, root = solve(code + list(t))
            third = (
                u
                - sum(two[q] for q in combinations(t, 2))
                + sum(single[i] for i in t)
                - solve0
            )
            rows.append([t, overlap, u, root, third])
        out.append(rows)
    return out
