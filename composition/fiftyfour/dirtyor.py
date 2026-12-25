"""Paid group reads with potentially faulty transmission."""

from . import _refresh


def run(times, inputs):
    return _refresh.run(inputs, False)
