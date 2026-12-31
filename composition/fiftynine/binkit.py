"""Kit size and private additions on all three marked instruments."""

from ._binmenu import price
from ._binprices import Instrument


def run(times=None, inputs=None):
    return [price(Instrument(p)) for p in (6, 7, 8)]
