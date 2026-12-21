"""Independent replay in physical coordinates of all retained bases."""

from collections import Counter
from functools import reduce
from operator import xor

from ..twentysix.matrix import forced
from .common import HERE, batch, get


def run(times, inputs):
    panel = get("matrix", inputs)
    table = {(k, m): (s, u, v) for k, (m, s, u, n, *v) in forced()}
    jobs = []
    for k, m, nums, trials, rows in panel:
        s, u, v = table[k, m]
        assert len(rows) == nums[-1]

        def eval_mask(t):
            return reduce(xor, (x for j, x in enumerate(v) if t >> j & 1))

        for r, x, y in rows:
            assert r.bit_count() == 2 and x & r and y & r and (x ^ y) & r
            jobs.append(
                (
                    k,
                    [
                        m,
                        s,
                        u,
                        *[v[j] for j in range(7) if not r >> j & 1],
                        eval_mask(x),
                        eval_mask(y),
                    ],
                )
            )
    raw = batch("retained", jobs, times, 2, HERE.parent / "twentyseven")
    assert all(all(len(r) == 1 for r in group) for group in raw.values())
    assert Counter((k, r[0]) for k, g in raw.items() for r in g) == Counter(
        (k, r[0]) for k, r in jobs
    )
    return dict(passed=len(jobs), keys=len({(k, r[0]) for k, r in jobs}), records=jobs)
