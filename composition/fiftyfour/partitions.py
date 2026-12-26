"""Original questions, one specified deletion, and all identical answer sets."""

from ._warmplans import preserved, source


def run(times, inputs):
    game, seq = source()
    return {k: preserved(game, seq, k) for k in ["fixed", "drop", "groups"]}
