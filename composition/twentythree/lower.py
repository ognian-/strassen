"""Audit every distinct lower-rank pair on each new rank-nine survivor."""

import json
from pathlib import Path

from ..thirteen.matrix import survey


def run(times, inputs):
    prev = json.loads((inputs / "nine.json").read_text())
    masks = {k: [a[0] for a in v if not a[2]] for k, v in prev.items()}
    todo = [(k, v[i : i + 10]) for k, v in masks.items() for i in range(0, len(v), 10)]
    return audit(masks, todo, times)


def audit(masks, todo, times):
    rows = survey("lower", todo, times, 3, Path(__file__).parent)
    out = {}
    for k, lines in rows.items():
        out[k] = [list(map(int, l.split())) for l in lines]
        assert [x[0] for x in out[k]] == masks[k]
    return out
