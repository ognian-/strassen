"""Follow-up to the smaller width box."""

from .coupled import solve


def run(times, inputs):
    return solve(inputs, 100, 25000)
