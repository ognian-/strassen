"""Expanded direction bank. Strip dispensable bans in batches."""

from ..fortythree import variations


def run(times, inputs):
    return variations.run(times, inputs, True)
