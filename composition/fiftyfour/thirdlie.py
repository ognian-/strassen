"""The shared decision on the first adjacent multiplicity profile with a swap gap."""

from . import _askdates


def run(times, inputs):
    return _askdates.run(times, inputs, [3, 3, 2], ["pick"])
