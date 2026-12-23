"""One more pool threshold, with availability and price bounds."""

from ..fortyfive.variations import run as search


def run(times, inputs):
    return search(times, inputs, level=2)
