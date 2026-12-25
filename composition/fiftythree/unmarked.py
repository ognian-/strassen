"""Two controls separate the installed split from its preset assignment."""

from ._installs import scenarios
from .installs import work


def run(times, inputs):
    from multiprocessing import Pool

    one = next(scenarios())[:1]
    empty = one + [[16, [199], []]]
    with Pool(4) as workers:
        return workers.map(work, [(s, b) for s in (one, empty) for b in (False, True)])
