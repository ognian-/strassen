"""Exact trade-off between the maximum individual and grouped rotation losses."""

from ._risks import analyze


def run(times, inputs):
    return analyze(inputs, True)
