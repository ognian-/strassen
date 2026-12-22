"""Edge-by-edge changes, including polarity, when a seventh variable is added."""

from .common import get
from collections import defaultdict, Counter


def run(times, inputs):
    panel = get("harmonics", inputs)
    by = defaultdict(list)
    columns = []
    for x, rows in panel["columns"].items():
        kept = []
        hist = Counter()
        for parent, old, new in rows:
            a, b = panel["graphs"][old][0]
            c, d = panel["graphs"][new][0]
            assert a | b == c | d == (1 << len(panel["edges"])) - 1
            keep = (a & c, b & d)
            lost = (a & ~c, b & ~d)
            added = (c & ~a, d & ~b)
            hist[tuple(t.bit_count() for t in (*lost, *added))] += 1
            kept.append((parent, keep))
        by[tuple(kept)].append(int(x))
        columns.append([int(x), len(rows), sorted(hist.items())])
    return dict(columns=sorted(columns), classes=sorted(sorted(g) for g in by.values()))
