"""Paid group reads with verified transmission."""

from . import _refresh


def run(times, inputs):
    return _refresh.run(inputs, True)
