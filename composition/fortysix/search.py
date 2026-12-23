"""All placements for two counts. Cap the designated extra service at radius minus one."""

from functools import partial

from ..fortyfive.search import hall, placements


def run(times, inputs):
    return placements(partial(hall, full=True))
