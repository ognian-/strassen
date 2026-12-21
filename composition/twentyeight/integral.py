"""Refine the common lower endpoint after the larger capped run."""

from .coupled import solve


def run(times, inputs):
    return solve(inputs, 56, 500000)
