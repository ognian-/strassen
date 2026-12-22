"""Count necessary signed profiles at every width, replay both tails."""

from .harmonics import signals, optimize


def run(times, inputs):
    return signals(lambda g, *args: optimize(g, *args, wide=True))
