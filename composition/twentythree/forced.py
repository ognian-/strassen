"""Try an internal-product-aware span at each forced pair in both populations."""

import json
from pathlib import Path

from ..thirteen.matrix import survey
from .representatives import groups


def run(times, inputs):
    prev, todo = groups()
    jobs = [(k, [m]) for a, n, m, k in todo] + [(k, [m]) for k, m in prev]
    for name in ["lower", "backfill"]:
        for k, rows in json.loads((inputs / (name + ".json")).read_text()).items():
            jobs.extend(
                (k, [m])
                for m, bad, _, low, direct, *_ in rows
                if not bad and low > direct
            )
    result = survey("forced", jobs, times, 3, Path(__file__).parent)
    out = {}
    for k, lines in result.items():
        out[k] = [list(map(int, l.split())) for l in lines]
        masks = [m for j, [m] in jobs if j == k]
        assert [x[0] for x in out[k]] == masks and len(masks) == len(set(masks))
    return out
