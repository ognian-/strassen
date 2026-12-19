"""Repeat projected spanning with joint gains on the entire open rank-nine stratum."""

import json
from pathlib import Path

from ..campaign12 import ARCHIVE as XII
from ..campaign13 import ARCHIVE
from ..thirteen.matrix import survey


def residual():
    p = json.loads((ARCHIVE / "matrix.json").read_text())
    old = json.loads((XII / "sample.json").read_text())
    coverage = json.loads((ARCHIVE / "coverage.json").read_text())
    result = {}
    for k, v in p.items():
        covered = {r[0] for r in old[k]["9"] if r[2]}
        masks = [
            m for tag in ("no_inside", "with_inside") for m in v[tag]["open"] if m not in covered
        ]
        if len(set(masks)) != coverage["hosts"][k]["open9"]:
            raise ArithmeticError("join")
        result[k] = masks
    return result


def run(times, inputs):
    panel = residual()
    jobs = [(k, v[i : i + 2000]) for k, v in panel.items() for i in range(0, len(v), 2000)]
    samples = survey("matrix", jobs, times, 9, Path(__file__).parent)
    out = {}
    for k, lines in samples.items():
        masks = []
        stats = [0] * 7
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
