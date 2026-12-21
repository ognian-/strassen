"""Two non-native directions, retaining exactly five."""

from ..twentysix.matrix import forced
from .common import batch, get


def run(times, inputs):
    live = {(k, v[0]) for k, v, r in get("retained")["records"] if not r}
    jobs = [
        (k, [m, i, u, *v]) for k, (m, i, u, n, *v) in forced() if (k, m) not in live
    ]
    assert len(jobs) == 18 and len(live) == 103
    rows = batch("replace", jobs, times, 2)
    return [
        [
            k,
            row[0],
            row[1:6],
            row[6:14],
            [row[i : i + 3] for i in range(14, len(row), 3)],
        ]
        for k, group in rows.items()
        for row in group
    ]
