"""Physical replay and another-leg supplier test."""

from collections import Counter
from functools import reduce
from operator import xor
from pathlib import Path

from ..twentyeight import retained as r


def run(times, inputs):
    panel = r.get("matrix", inputs)
    table = {(k, m): (s, u, v) for k, (m, s, u, n, *v) in r.forced()}
    jobs = []
    for row in panel:
        k, m = row["host"], row["mask"]
        s, u, v = table[k, m]
        for mask, a, b, c in row["passed"]:
            digits = [1 << i for i in range(7) if not mask >> i & 1]
            z = digits[:4] + [a, b, c]
            assert len(digits) == 4 or len(digits) == 5 and a == digits[4]
            values = [
                reduce(xor, (x for i, x in enumerate(v) if h >> i & 1)) for h in z
            ]
            jobs.append((k, [m, s, u, *values]))
    audit = r.batch(
        "retained",
        jobs,
        times.setdefault("physical", {}),
        3,
        r.HERE.parent / "twentyseven",
    )
    assert all(len(q) == 1 for rows in audit.values() for q in rows)
    panel = r.batch(
        "supplier", jobs, times.setdefault("common", {}), 3, Path(__file__).parent
    )
    outcomes = Counter()
    for k, rows in panel.items():
        for m, *v in rows:
            outcomes.update(h.bit_count() for h in v[2::3])
    return dict(records=jobs, results=panel, forced=outcomes)
