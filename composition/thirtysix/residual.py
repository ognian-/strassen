from ..twentynine.matrix import batch
from ..thirtytwo.common import earlier
from ..thirtythree.common import get
from pathlib import Path
from collections import defaultdict


def run(times, inputs):
    panel = earlier("supplier")
    tasks = []
    queue = defaultdict(list)
    for k, i, m, s, choices in get("coupled"):
        entry = panel["records"][i][1]
        for extra in [*[r[:3] for r in choices if r[3] < 0]]:
            for j in range(7):
                if j in [s[0], extra[0]]:
                    continue
                q = [j, *s[1:]]
                tasks.append((k, entry + [2] + q + extra))
                queue[k].append([i, m, q, extra])
    assert len(tasks) == 20
    raw = batch("residual", tasks, times, 2, Path(__file__).parent)
    out = []
    for k, entries in queue.items():
        for q, (m, *v) in zip(entries, raw[k], strict=True):
            assert q[1] == m
            tags = list(zip(*[iter(v)] * 3, strict=True))
            out.append([k, *q, tags])
    return out
