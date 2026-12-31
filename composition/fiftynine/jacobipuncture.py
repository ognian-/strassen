"""Nonedge certificates, failed elimination, and the price of an exact fifth group."""

from ._jacobimarks import marks
from ._jacobipuncture import punctures


def run(times, inputs):
    return {"graphs": punctures(), "marks": marks()}
