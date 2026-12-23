"""One strict cap and a third cost coordinate."""

from ..fortyfive.exchange import run as trace


def run(times, inputs):
    return trace(times, inputs, margin=10, tight=True)
