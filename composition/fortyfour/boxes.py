"""One three-cycle of span at most six, or two disjoint neighboring swaps."""

from itertools import combinations

from ..fortythree.returns import run as replay


def run(times, inputs):
    def moves(order):
        for i, j, k in combinations(range(43, len(order)), 3):
            if k - i <= 6:
                yield (i, j), (j, k)
                yield (j, k), (i, j)
        for i, j in combinations(range(43, len(order) - 1), 2):
            if j > i + 1:
                yield (i, i + 1), (j, j + 1)

    return replay(times, inputs, moves)
