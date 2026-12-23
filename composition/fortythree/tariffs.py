"""Reopen the common prefix with a larger ceiling and tabulate each subcap."""

from .exchange import run as extend


def run(times, inputs):
    return extend(times, inputs, 32)
