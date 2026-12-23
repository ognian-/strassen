"""Smallest sets of first replies blocking every possible first probe."""

from itertools import combinations

from ..fortythree import recovery


def run(times, inputs):
    return [
        [pair, recovery.solve_all(1, 1, True, pair, True)]
        for pair in combinations(recovery.r.BITS, 2)
    ]
