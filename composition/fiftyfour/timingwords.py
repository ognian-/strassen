"""Shared transcript before disclosure of the write cap."""

from . import _askdates


def run(times, inputs):
    return _askdates.run(times, inputs, [4, 2, 2], ["pick", "set"], both=True)
