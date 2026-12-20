"""An alternative first direction on the old lower pairs and a first pass on new ones."""

from .common import get
from .matrix import prepare


def jobs(inputs):
    opened = get("ledger")["sampled_open9"]
    for k, rows in get("revisit").items():
        for m, bad, i, u, *_ in rows:
            if not bad:
                assert m in opened[k]
                yield k, [m, 9, 1, i, u]
    for k, rows in get("forced", inputs).items():
        for m, bad, *_ in rows:
            if not bad:
                yield k, [m, 9, 0]


def run(times, inputs):
    result = prepare(list(jobs(inputs)), times, 6)
    return result
