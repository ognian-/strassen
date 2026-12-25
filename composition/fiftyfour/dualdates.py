"""Shared transcript before disclosure of the write cap."""

from . import _askdates


def run(times, inputs):
    return _askdates.run(times, inputs, [4, 4], ["pick", "set", "bill"], both=True)
