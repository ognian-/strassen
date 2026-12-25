"""Disclosed retrospective two-risk curve after opening the final windows."""

from ._risks import analyze


def run(times, inputs):
    return analyze(inputs, False)
