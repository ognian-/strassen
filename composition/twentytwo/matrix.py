"""Run every unresolved rank-eight window and retain the original mask and a path."""

import json
from pathlib import Path

from ..campaign21 import ARCHIVE
from ..thirteen.matrix import survey


def panels():
    rows = json.loads((ARCHIVE / "matrix.json").read_text())["windows"]
    return {
        k: [r[0] for r in sorted(v, key=lambda r: any(r[1:10])) if not r[10]]
        for k, v in rows.items()
    }


def run(times, inputs):
    panel = panels()
    jobs = [(k, masks[j : j + 3]) for k, masks in panel.items() for j in range(0, len(masks), 3)]
    result = survey("matrix", jobs, times, 4, Path(__file__).parent)
    out = {}
    for k, data in result.items():
        rows = [list(map(int, r.split())) for r in data]
        assert [x[0] for x in rows] == panel[k]
        out[k] = rows
    return out
