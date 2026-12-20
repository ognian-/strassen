"""Probe the observed crossover on fresh two-failure rows, without refitting K."""

from .comparisons import evaluate
from .intermediate import population


def run(times, inputs):
    return evaluate(times, population, range(22240, 22243), [2])
