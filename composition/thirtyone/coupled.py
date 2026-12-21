"""A same-slot supplier pair fixes all three legs."""

from collections import defaultdict
from pathlib import Path

from ..twentynine.matrix import batch
from .common import earlier


def run(times, inputs):
    panel = earlier("supplier")
    records = {k: iter(rows) for k, rows in panel["results"].items()}
    jobs = []
    queue = defaultdict(list)
    for i, (k, entry) in enumerate(panel["records"]):
        m, *row = next(records[k])
        assert entry[0] == m
        tags = list(zip(*[iter(row)] * 3, strict=True))
        for h, y, a in tags:
            for j, z, b in tags:
                if h >= j or a != b or a.bit_count() != 1:
                    continue
                suffix = [a.bit_length() - 1, h, y, j, z]
                jobs.append((k, entry + suffix))
                queue[k].append([i, m, suffix])
    assert len(jobs) == 374
    raw = batch("coupled", jobs, times, 4, Path(__file__).parent)
    out = []
    for k, seq in queue.items():
        for (i, m, s), (u, mask, h) in zip(seq, raw[k], strict=True):
            assert m == u
            out.append([k, i, m, s, mask, h])
    return out
