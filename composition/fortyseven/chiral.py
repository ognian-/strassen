"""Recompute the full symbolic comparison with perturbed paired fees."""

from ..fortyfive.chiral import solve


def run(times, inputs):
    return [[h, solve((3,), h)] for h in (0, 3, 5, 17)]
