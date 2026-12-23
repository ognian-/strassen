"""Location-dependent marks on binary trees and signed presentations."""

from itertools import combinations

from ..retrospective.gadgets import _signings, minimum_recipes, multiply, pairings
from ..retrospective.trees import (
    binary,
    clock_reading,
    inverse,
    liu,
    odd_children,
    signature,
)


def read(t):
    return tuple(sorted(signature(liu(c), 1) for c in t))


def run(times, inputs):
    p, q = binary()["trees"]
    assert read(p) != read(q) and read(p[::-1]) == read(p)
    a, b = ((p, p), (q, q)), ((p, q), (p, q))
    assert read(a) == read(b)

    def deeper(t):
        return sorted(tuple(sorted(read(g) for g in c)) for c in t)

    assert deeper(a) != deeper(b)
    roots = {1}
    for _ in range(4):
        roots.update([x for u in roots for d, x in odd_children(u)])
    clock = {r: inverse(r, 3) for r in sorted(roots)}
    u, v = next(
        (i, j)
        for i, j in combinations(clock, 2)
        if clock_reading(clock[i]) == clock_reading(clock[j])
        and clock_reading(clock[i], True) != clock_reading(clock[j], True)
    )
    delta = clock_reading(clock[u], True) - clock_reading(clock[v], True)
    gates = []
    for recipe in minimum_recipes((4,) * 3, multiply(2), 7):
        for terms, err in _signings(2, recipe):
            if err:
                continue
            assert not pairings(terms)
            gates.append(tuple(tuple(tuple(row) for row in term) for term in terms))
    counts = []
    for k in range(8):
        rows = [
            (len({tuple(g[i] for i in S) for g in gates}), S)
            for S in combinations(range(7), k)
        ]
        counts.append([min(rows)[0], *max(rows)])
    x, y, z = gates[0][0]
    extra = [(x, y, tuple(c * v for v in z)) for c in (2, -1)] + list(gates[0][1:])
    assert not pairings(extra)

    def products(g):
        return len({(x, y) for x, y, z in g})

    return {
        "cut": [read(p), read(q)],
        "lifted": [deeper(a), deeper(b)],
        "clock": [u, v, clock[u], clock[v], sorted(delta.items())],
        "ordered": len(gates),
        "marks": counts,
        "products": [[len(g), products(g)] for g in (gates[0], extra)],
    }
