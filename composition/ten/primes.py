"""Forward polynomial panels with the last IX union shortlist frozen."""

from ..campaign9 import ARCHIVE
from ..nine.primes import run as panels


def run(times, inputs):
    return panels(times, inputs, archive=ARCHIVE, frozen_start=304, starts=(336, 368))
