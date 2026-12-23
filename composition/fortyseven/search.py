"""Tighten both extra stores."""

from functools import partial

from ..fortyfive.search import hall, placements


def run(times, inputs):
    return placements(partial(hall, full=True, both=True))
