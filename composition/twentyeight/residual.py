"""Return to all seven alternate insertions at the previous capped budget."""

from .last import solve


def run(times, inputs):
    return solve(inputs, 100, 100000)
