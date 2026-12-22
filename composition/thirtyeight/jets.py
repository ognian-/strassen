"""Test additivity of singleton read savings on all two-term extensions."""

from ..thirtyseven.common import get, past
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
    for _, _, code in get("jets")["choices"]:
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
        both = []
        for (u, r, a), (v, t, b) in combinations(extra, 2):
            z, root = solve(code + [a, b])
            both.append([z, a, b, root, u + v - z - solve0])
        out.append([code, solve0, sorted(extra), sorted(both)])
    return out
