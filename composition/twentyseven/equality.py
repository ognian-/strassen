"""Exhaust all remaining count vectors at the minimum with literal validation."""

from .boundary import get, augment, exhaust
from .representations import Counter, LETTERS, full, tables


def run(times, inputs):
    panel = get("boundary", inputs)
    g = augment(get("ceiling", inputs), panel["extra"])
    jobs = [r[:4] for r in panel["result"] if len(r) > 6]
    records = exhaust(inputs, jobs, 0, g, enumerate_boxes=True)
    candidates = sorted(
        {(z, *x[:5], 0, *x[5:]) for z, i, j, n, rows in records for x in rows}
    )
    assert tuple(get("representations")["trials"][0][1]) in candidates
    letters, info, _ = tables()
    out = []
    for w in candidates:
        assert sum(w) == 303
        result = full(letters, info, Counter(dict(zip(LETTERS, w, strict=True))))
        valid = all(result[f"{m}/0"][-1] == 0 < result[f"{m}/1"][-1] for m in (2, 3))
        out.append([w, valid, result])
    return dict(records=records, trials=out)
