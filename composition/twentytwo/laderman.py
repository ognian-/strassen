"""Close the remaining Laderman rank-eight masks by a direct nested replay."""

import json
from pathlib import Path

from .matrix import survey


def run(times, inputs):
    auto = json.loads((inputs / "automatic.json").read_text())
    hard = json.loads((inputs / "uncapped.json").read_text())
    covered = {
        m
        for h, n, k, m, *_ in json.loads((inputs / "isomorphisms.json").read_text())
        if k == "laderman"
    }
    covered.add(hard["laderman"][0])
    masks = [m for m, x, *_ in auto["laderman"] if x and m not in covered]
    data = survey("uncapped", [("laderman", [m]) for m in masks], times, 6, Path(__file__).parent)
    rows = [list(map(int, line.split())) for line in data["laderman"]]
    assert [x[0] for x in rows] == masks
    return rows
