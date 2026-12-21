"""Prune a four-direction exchange as each new subset becomes testable."""

from collections import Counter
from pathlib import Path

from ..twentynine.matrix import batch, forced
from .common import old


def run(times, inputs):
    panel = old("matrix")
    table = {(k, m): (s, u, v) for k, (m, s, u, n, *v) in forced()}
    jobs = []
    for row in panel:
        if row["passed"]:
            continue
        k, m = row["host"], row["mask"]
        s, u, v = table[k, m]
        jobs.append((k, [m, s, u, *v]))
    assert len(jobs) == 6
    raw = batch("four", jobs, times, 4, Path(__file__).parent)
    scan = []
    for k, rows in raw.items():
        for m, *vals in rows:
            assert len(vals) == 21 + 5 * vals[19]
            scan.append(
                [k, m, vals[:21], [vals[i : i + 5] for i in range(21, len(vals), 5)]]
            )
    before = old("supplier")
    # Two named suppliers must use the same basis slot if both are
    # forced to share it. Otherwise they can be different products.
    counts = Counter()
    suppliers = []
    for k, rows in before["results"].items():
        for m, *r in rows:
            tags = list(zip(*[iter(r)] * 3, strict=True))
            accepted = []
            for h, y, a in tags:
                for j, z, b in tags:
                    if h >= j:
                        continue
                    kind = (
                        "impossible"
                        if max(a.bit_count(), b.bit_count()) > 1
                        else "shared"
                        if a & b
                        else "distinct"
                        if a and b
                        else "free"
                    )
                    counts[kind] += 1
                    if kind == "shared":
                        accepted.append([h, y, j, z, a])
            suppliers.append([k, m, accepted])
    assert len(suppliers) == 581
    return dict(scan=scan, counts=counts, shared=suppliers)
