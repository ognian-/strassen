"""One more deletion on the eight- and nine-vertex graphs."""

from ..nineteen import transport


def run(times, inputs):
    return transport.run(times, inputs, (4, 4, 5))
