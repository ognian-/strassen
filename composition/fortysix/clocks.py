"""Swap the preferred and transverse axes before subdivision."""

from ..fortyfive.clocks import run as compare


def run(times, inputs):
    return compare(times, inputs, majority=True)
