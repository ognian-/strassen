"""Check 3-bit replies with the same physical pair."""

from itertools import combinations

from ..fortyfive.recovery import r, solve_all


def run(times, inputs):
    return [
        [x, pair, solve_all(1, 1, True, pair, extra=(x, x), cores=True)]
        for x in range(3)
        for pair in combinations(r.BITS, 2)
    ]
