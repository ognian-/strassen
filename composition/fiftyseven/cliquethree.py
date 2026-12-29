"""Nested extremizers of cardinality at fixed unary and binary rank."""

from itertools import combinations_with_replacement
from math import prod

from ..fortyseven.common import past
from ._triface import envelope, greedy, predicted, realize, triangle


def triangles(edges):
    E = {tuple(sorted(e)) for e in edges}
    assert len(edges) == len(E)
    return sum(
        1
        for (i, u), (j, v) in E
        if i == 0 and j == 1
        for (k, x), (h, w) in E
        if k == 0 and h == 2 and u == x and ((1, v), (2, w)) in E
    )


def run(times, inputs):
    logs = []
    cuts = []
    for sizes in combinations_with_replacement(range(6), 3):
        curve, _ = triangle(*sizes)
        trial, edges = greedy(sizes)
        assert trial == curve and len(edges) == len(curve) - 1
        assert all(
            triangles(edges[:i]) == h == triangles(realize(sizes, i))
            for i, h in enumerate(curve)
        )
        logs.append([sizes, curve])
        for k in range(4):
            doses = envelope(k, sizes)
            assert doses == predicted(k, sizes)
            N = (1 << k) * prod(a + 1 for a in sizes)
            r = len(doses) - 1
            q, m = divmod(N, r)
            assert doses[r] == N
            gap = min(((q + 1) * j - doses[j] for j in range(7, m)), default=None)
            cuts.append(
                {
                    "binary": k,
                    "parts": sizes,
                    "maxima": doses,
                    "size": N,
                    "rank": r,
                    "labels": q + int(bool(m)),
                    "last": m,
                    "gap": gap,
                }
            )
    control = envelope(4, (0, 3, 5))
    assert control[1:] == past(56, "eighteenpins")["exception"]["envelope"]
    return {"mixed": logs, "ranks": cuts, "control": control}
