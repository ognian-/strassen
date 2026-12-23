"""Predict one further observed volume at fixed checkpoints."""

from ..fortyfive.meta import run as measure
from .common import get


def run(times, inputs):
    rows = measure(times, inputs, 4)
    # Construct just the layer sizes through three errors. No slice
    # or coefficient gets a free rejection when this bound is used.
    cost = sum(n for k, n in get("boxes4")["rejected"])
    return dict(rows=rows, setup=cost)
