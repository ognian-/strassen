"""Swap the independent last and middle excursions. Pay for waiting two blocks."""

from ..fortyfive.versions import run as score


def run(times, inputs):
    return score(times, inputs, [0, 1, 2, 3, 4, 7, 5, 6])
