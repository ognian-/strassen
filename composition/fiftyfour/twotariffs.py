"""Exact two-length Pascal optimization at word price 1."""

from . import _twosizes


def run(times, inputs):
    return _twosizes.run(times, inputs, 1)
