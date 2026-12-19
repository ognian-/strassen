"""Project and test actual rank-one extensions on the remaining rank-nine masks."""

import json
from pathlib import Path

from ..campaign15 import ARCHIVE
from ..fifteen import matrix as prev
from ..thirteen.matrix import survey


def residual():
    before = prev.residual()
    table = json.loads((ARCHIVE / "matrix.json").read_text())
    out = {}
    for k, masks in before.items():
        drop = set(table[k]["excluded"])
        out[k] = [m for m in masks if m not in drop]
        if len(out[k]) != table[k]["left"]:
            raise ArithmeticError("join")
    return out


def run(times, inputs):
    panel = residual()
    jobs = [(k, v[i : i + 2000]) for k, v in panel.items() for i in range(0, len(v), 2000)]
    samples = survey("matrix", jobs, times, 9, Path(__file__).parent)
    out = {}
    for k, lines in samples.items():
        masks = []
        stats = [0] * 13
        for line in lines:
            if line.startswith("stats"):
                stats = [x + int(y) for x, y in zip(stats, line.split()[1:], strict=True)]
            else:
                masks.append(int(line))
        if (
            stats[0] != len(panel[k])
            or len(set(masks)) != len(masks)
            or not set(masks) <= set(panel[k])
        ):
            raise ArithmeticError("coverage")
        out[k] = dict(stats=stats, excluded=masks, left=stats[0] - len(masks))
    return out
