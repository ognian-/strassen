"""Actual Work2 supports, concurrency restrictions and transported heat."""

from itertools import combinations
from math import comb
from fractions import Fraction as Q
from ..pascal_routes import work2_loops, contract, flow, pairing


def faces(support):
    labels = list(support)
    forbidden = [(a, b) for a, b in combinations(labels, 2) if support[a] & support[b]]
    sizes = [1]
    witness = []
    for n in range(1, len(labels) + 1):
        valid = [
            x
            for x in combinations(labels, n)
            if all(i not in x or j not in x for i, j in forbidden)
        ]
        if not valid:
            break
        sizes.append(len(valid))
        witness = max(valid)
    return dict(betti=sizes, maximum=witness, edges_lost=len(forbidden))


def work():
    loops = work2_loops()
    full = {k: flow(x) for k, x in loops.items()}
    shrunk = {k: flow(contract(x)) for k, x in loops.items()}
    shared = {
        str((i, j)): pairing(full[i], full[j])
        for i, j in combinations(loops, 2)
        if pairing(full[i], full[j])
    }
    assert set(shared.values()) == {1} and len(shared) == 3
    assert all(pairing(c, c) == 4 for c in full.values())
    assert all(pairing(c, c) == 3 for c in shrunk.values())
    panels = {
        "vertex": faces({k: set(v) for k, v in loops.items()}),
        "edge": faces({k: set(v) for k, v in full.items()}),
        "contracted": faces({k: set(v) for k, v in shrunk.items()}),
    }
    assert panels["edge"]["betti"] == [
        comb(11, k) + (3 * comb(11, k - 1) if k else 0) for k in range(13)
    ]
    return dict(shared=shared, panels=panels)


def heat(births, z):
    # At t=1 the two old vertices are isolated. At t=3 the only edge is 0--1.
    # z=exp(-2u), heat time u on the receiving graph. Keep the inclusion.
    z = Q(z)
    h = [[(1 + z) / 2, (1 - z) / 2, 0], [(1 - z) / 2, (1 + z) / 2, 0], [0, 0, 1]]
    cols = [i for i, b in enumerate(births) if b <= 1]
    a, b = cols
    minors = [
        h[i][a] * h[j][b] - h[i][b] * h[j][a] for i, j in combinations(range(3), 2)
    ]
    return dict(
        rank=2 if any(minors) else 1, squared_area=str(sum(x * x for x in minors))
    )


def run():
    return dict(
        work2=work(),
        transport={
            name: [heat(b, z) for z in (1, Q(1, 2), 0)]
            for name, b in (("X", (0, 1, 2)), ("Y", (0, 2, 1)))
        },
    )
