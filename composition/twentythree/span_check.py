"""Cross-check all outer duals and every separating branch without the index."""

import json
from pathlib import Path

from ..thirteen.matrix import survey


def run(times, inputs):
    jobs = []
    for k, group in json.loads((inputs / "continue_span.json").read_text())[
        "rows"
    ].items():
        for m, bad, i, u, c, *rest in group:
            assert bool(bad) == bool(c)
            good = rest[4:]
            jobs.append((k, [m, i, u, c, len(good), *good]))
    raw = survey("span_check", jobs, times, 12, Path(__file__).parent)
    return {k: [list(map(int, l.split())) for l in lines] for k, lines in raw.items()}
