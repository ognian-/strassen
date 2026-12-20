"""An uncapped same-leg continuation on the unresolved forced representatives."""

import json
from collections import Counter
from pathlib import Path

from ..thirteen.matrix import survey


def run(times, inputs):
    def get(n):
        return json.loads((inputs / (n + ".json")).read_text())

    reps = get("representatives")
    paired = {(k, r[0]) for k, v in get("forced").items() for r in v if r[1]}
    ready = {(k, r[0]) for k, v in get("matrix").items() for r in v if r[5]}
    full = {i for i, x, y in get("uncapped") if x[1]}
    jobs = []
    count = Counter()
    for i, r in enumerate(reps):
        flag = r["automatic"]
        if flag < 0 or i in full:
            continue
        k, m = r["host"], r["mask"]
        if (
            (k, m) not in ready
            or (k, m) in paired
            or any((j, n) in paired for j, n, *_ in r["copies"])
        ):
            continue
        jobs.append((k, [m]))
        count[flag] += 1
    raw = survey("continue_span", jobs, times, 11, Path(__file__).parent)
    return dict(
        eligible=count,
        rows={k: [list(map(int, l.split())) for l in v] for k, v in raw.items()},
    )
