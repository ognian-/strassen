"""All fresh trees, with no numerical fee cut."""

from ._warmplans import source, unrestricted


def run(times, inputs):
    game, _ = source()
    return unrestricted(game)
