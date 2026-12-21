"""Remove a third compatible product and test each remaining projection."""

from collections import defaultdict
from pathlib import Path

from ..twentynine.matrix import batch
from .common import earlier


def run(times, inputs):
    panel = earlier("supplier")
    records = {k: iter(rows) for k, rows in panel["results"].items()}
    jobs = []
    queue = defaultdict(list)
    import json

    passed = defaultdict(list)
    for k, i, m, s, choices in json.loads((inputs / "coupled.json").read_text()):
        for a, u, w, test, _ in choices:
            if test < 0:
                passed[i].append((s, a, u, w))
    for i, (k, entry) in enumerate(panel["records"]):
        m, *row = next(records[k])
        assert entry[0] == m
        tags = list(zip(*[iter(row)] * 3, strict=True))
        for first, r, y2, z2 in passed.get(i, []):
            l, h, y, j, z = first
            assert (h, y, 1 << l) in tags and (j, z, 1 << l) in tags
            queries = [
                [a, u, w]
                for a in range(7)
                if a not in (l, r)
                for b, u, t in tags
                if b == h and t in (0, 1 << a)
                for c, w, v in tags
                if c == j and v in (0, 1 << a)
            ]
            jobs.append(
                (k, entry + first + [r, y2, z2, len(queries)] + sum(queries, []))
            )
            queue[k].append([i, m, first + [r, y2, z2], queries])
    raw = batch("third", jobs, times, 4, Path(__file__).parent)
    out = []
    for k, seq in queue.items():
        for (i, m, s, queries), (u, *r) in zip(seq, raw[k], strict=True):
            assert m == u and len(r) == 2 * len(queries)
            out.append(
                [
                    k,
                    i,
                    m,
                    s,
                    [
                        [*a, b, c]
                        for a, b, c in zip(queries, r[::2], r[1::2], strict=True)
                    ],
                ]
            )
    return out
