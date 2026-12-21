"""One more unused direction on the same host and original window."""

from ..twentyfive.matrix import prepare
from .common import XXIV, XXV, XXVI, get


def jobs(inputs):
    opened = get("ledger")["sampled_open9"]
    first = {
        (k, r[0]): r[2:4]
        for k, v in get("revisit", XXIV).items()
        for r in v
        if not r[1]
    }
    for year in (XXV, XXVI):
        for k, v in get("revisit", year).items():
            for m, bad, n, plants, steps in v:
                if not bad:
                    first.setdefault((k, m), []).extend(u for s in steps for u in s[:2])
    for k, rows in get("revisit").items():
        for m, bad, n, plants, steps in rows:
            if bad:
                continue
            assert m in opened[k]
            seen = first.get((k, m), []) + [v for s in steps for v in s[:2]]
            yield k, [m, 9, len(seen) // 2, *seen]
    for k, rows in get("forced", inputs).items():
        for m, bad, *_ in rows:
            if not bad:
                yield k, [m, 9, 0]


def run(times, inputs):
    return prepare(list(jobs(inputs)), times, 3)
