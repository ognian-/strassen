"""Remove the node limit and test surviving counts against the fourteen tests."""

from .refine import close, get
from .representations import Counter, LETTERS, full, tables


def run(times, inputs):
    jobs = [
        (q["z"], 220, [i], (w, v))
        for q in get("strong", inputs)
        for i, (w, v, _) in enumerate(q["remaining"])
    ]
    closed = close(inputs, jobs, strengthen=True)
    trials = []
    letters, info, _ = tables()
    for z, i, nodes, cuts, *counts in closed:
        if counts:
            assert len(counts) == 8 and sum(counts) < 220
            w = [z, *counts[:5], 0, *counts[5:]]
            result = full(letters, info, Counter(dict(zip(LETTERS, w, strict=True))))
            trials.append([128 + sum(w), w, result])
    return dict(records=closed, trials=trials)
