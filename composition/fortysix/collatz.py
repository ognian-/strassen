"""Next coefficient transitions and fresh disjoint held-out cohorts."""

from ..fortyfive import cohorts, minor


def run(times, inputs):
    rows = minor.run(times, inputs, 126450)
    return dict(log=rows, cohorts=cohorts.run(times, inputs, 10))
