"""Resume the XX rank-nine survivors at budget eleven."""

import json
from pathlib import Path

from ..thirteen.matrix import survey


def run(times, inputs):
    old = json.loads((inputs / "nine.json").read_text())
    jobs = []
    for k, rows in old.items():
        todo = [m for m, _, prior, reason, *_ in rows if prior and not reason]
        jobs.extend((k, todo[i : i + 10]) for i in range(0, len(todo), 10))
    result = survey("deeper", jobs, times, 4, Path(__file__).parent)
    out = {}
    for k, lines in result.items():
        out[k] = [list(map(int, line.split())) for line in lines]
        assert [r[0] for r in out[k]] == [
            m for m, _, prior, reason, *_ in old[k] if prior and not reason
        ]
    return out
