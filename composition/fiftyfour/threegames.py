"""Both cuts marked or erased. Compare the four information prices at fixed tariffs."""

from collections import Counter
from itertools import product

from ..fiftythree._serial import compose, graph
from ._trinity import Triple, tariffs


def run(times, inputs):
    result = []
    tests = [
        *tariffs(),
        ([22, 20, 3], 17, 1),
        ([18, 0, 14], 20, 1),
        ([19, 12, 1], 11, 1),
    ]
    for P, d, U in tests:
        for a in (False, True):
            for fee in (d, 0):
                G = Triple(P, fee, U, a)
                for i, j in product(range(3), repeat=2):
                    _, S, H, _ = compose(graph(i, a), graph(j, a), P, fee, unit=U)
                    T = G.layer(j, ((0, 0),) * 3)
                    F = [G.one(i, (T[0][0], T[1][0], y)) for y in T[2]]
                    assert H[-1] == min(F)
                    assert S[-1] == G.one(
                        i, (T[0][0], T[1][0], tuple(map(min, zip(*T[2]))))
                    )
                rows = []
                counts = Counter()
                for code in product(range(3), repeat=3):
                    V = []
                    for reset in (False, True):
                        vals = G.solve(code, reset)
                        h, r, l, s = vals
                        if a and not code[0]:
                            assert h == l and s == r
                        if a and not code[1]:
                            assert h == r and s == l
                        j = l + r - h - s
                        counts[int(reset), (j > 0) - (j < 0), int(h > s)] += 1
                        V.append(vals)
                    rows.append([code, *V])
                assert len(rows) == 27
                result.append([P, fee, U, int(a), sorted(counts.items()), rows])
    return result
