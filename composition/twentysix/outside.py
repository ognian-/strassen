"""Recompute the witness span for each attempted rank-nine projection."""

from ..twentyfive.check import same


def run(times, inputs):
    return same("revisit", inputs, times)
