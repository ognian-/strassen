"""One substitution and one flagged erasure, either order."""

from itertools import product, combinations
from ..thirtythree.disclosure import variable


def run(times, inputs):
    result = []
    for q, common in product([2, 3, 4], [False, True]):
        cap, n, cost, group = variable(q, 6, common, 23, 4)
        checks = 0
        for (_, w), (_, v) in combinations(group, 2):
            for lost in range(-1, min(len(w), len(v))):
                assert (
                    sum(x != y for j, (x, y) in enumerate(zip(w, v)) if j != lost) >= 3
                )
                checks += 1
        result.append([q, common, cap, n, cost, group, checks])
    return result
