"""Recompute both symbolic naming partitions and retain every changed support."""

import json

import numpy as np

from ..fiftyfour.allnames import census, describe, expand, old
from ..fortyseven.common import past


def run(times, inputs):
    p = expand(old("forests")["index"]).min(1).astype(np.int64)
    k = np.flatnonzero(p)
    rows = census("allnames", k, "", 30, workers=3)
    assert json.loads(json.dumps(describe(rows, p[k]))) == past(54, "allnames")
    a = rows[:, 11] < rows[:, 12]
    b = rows[:, 15] < rows[:, 16]
    assert (a.sum(), b.sum()) == (1642, 2307)
    return {
        "overlap": [int((a & b).sum()), int((a & ~b).sum()), int((~a & b).sum())],
        "records": rows[a | b][:, [0, 11, 12, 15, 16, 17, 18, 20, 21, 24, 25]].tolist(),
        "totals": rows[:, [11, 12, 14, 15, 16, 17, 18, 20, 21, 24, 25]]
        .sum(axis=0)
        .tolist(),
    }
