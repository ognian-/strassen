"""Apply the new lower-rank cut obstruction to earlier pair-screen survivors."""

import json

from ..campaign22 import ARCHIVE
from .lower import audit


def run(times, inputs):
    prev = json.loads((ARCHIVE / "nine.json").read_text())
    masks = {k: [a[0] for a in v if not a[3]] for k, v in prev.items()}
    todo = [(k, v[i : i + 10]) for k, v in masks.items() for i in range(0, len(v), 10)]
    assert sum(map(len, masks.values())) == 7425
    return audit(masks, todo, times)
