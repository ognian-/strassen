"""Trace obstruction and deletion-plane support. The field is Q."""

from collections import Counter
from itertools import combinations

import sympy as s


def run(times, inputs):
    # Singleton identity and a zero independent. Both normalized halves are minimal.
    marked = Counter()
    for u, v in combinations(range(1, 16), 2):
        for centre, aux in [(u, v), (v, u)]:
            for x in range(16):
                if x in (centre, aux):
                    continue
                t = [
                    sum(
                        (-1) ** ((j & (centre ^ x)).bit_count())
                        for j in range(16)
                        if ((j & (centre ^ aux)).bit_count() & 1) == h
                    )
                    for h in range(2)
                ]
                assert t == [0, 0]
                marked[tuple(t)] += 1
    # General-position block and split support attain +2.
    cases = []
    for X in ([(0, 1), (0, 2), (1, 0), (3, 0)], [(1, 1), (2, 2), (3, 3), (4, 4)]):
        K = s.Matrix([[1, 0], [1, 0], [0, 1], [0, 1]])
        D = s.diag(*(x + y for x, y in X))
        V = D.inv() * K
        B = V.row_join(K)
        U = B.inv()[:2, :]
        assert U * V == s.eye(2) and U * K == s.zeros(2)
        assert all(U * s.diag(*t) * V == s.zeros(2) for t in zip(*X))
        cases.append(
            [
                X,
                [[str(v) for v in row] for row in U.tolist()],
                [[str(v) for v in row] for row in V.tolist()],
            ]
        )
    return dict(
        trace=sorted(marked.items()),
        two=cases,
        removed=["2+2+unused", "4+unused"],
        pending=["2+2+2", "2+4", "6", "1+2+3", "1+5"],
    )
