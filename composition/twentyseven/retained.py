"""Larger simultaneous quotients after successful basis exchanges."""

from collections import Counter
from .matrix import forced
from .common import get, batch


def run(times, inputs):
    panel = {(k, m): r for k, m, r in get("matrix", inputs)[:31]}
    jobs = []
    counts = Counter()
    for k, (m, i, u, n, *vs) in forced():
        if (k, m) not in panel:
            jobs.append((k, [m, i, u, *vs]))
        else:
            for mask, leg, x, legal, c, *tail in panel[k, m]:
                if legal:
                    assert i == leg and c == 6 and not tail
                    jobs.append(
                        (
                            k,
                            [
                                m,
                                i,
                                u,
                                *[v for j, v in enumerate(vs) if mask >> j & 1],
                                x,
                            ],
                        )
                    )
    raw = batch("retained", jobs, times, 1)
    by = {k: iter(t) for k, t in raw.items()}
    result = []
    for k, job in jobs:
        m, *pairs = next(by[k])
        assert job[0] == m
        c = Counter(x.bit_count() for x in pairs[::2])
        counts[(k, m) in panel, bool(c[3]), bool(c[4])] += 1
        result.append([k, job, pairs])
    return dict(counts=sorted(counts.items()), records=result)
