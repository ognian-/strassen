"""Shared transcript before disclosure of the write cap."""

from . import _askdates


def run(times, inputs):
    return _askdates.run(times, inputs, [3, 3, 2], ["pick", "set", "bill"], both=False)
