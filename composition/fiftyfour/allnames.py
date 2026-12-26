"""Every permutation of the ten internal names, counted by order constraints."""

import numpy as np

from ..fiftythree._forests import expand
from ..fiftythree.forests import stats
from ._reassoc import census
from .common import old


def describe(rows, p):
    (
        k,
        fail7,
        n7,
        z7,
        a7,
        b7,
        c7,
        d7,
        fail8,
        n,
        z,
        a,
        b,
        c,
        d,
        lo,
        hi,
        total,
        work,
        wins,
        blocked,
        peak,
        loss,
        floor_peak,
        canonical_work,
        canonical_cost,
        floor_work,
        floor_price,
        raw_work,
        regained,
    ) = rows.T
    N = 3628800
    assert np.all(fail8 == 0)
    assert np.all((a >= p) & (lo >= p) & (hi <= b) & (lo <= a))
    assert np.all((a <= d) & (d <= b) & (a * N <= c) & (b * N >= c))
    assert np.all((lo * N <= total) & (hi * N >= total) & (total <= c))
    assert np.all((d7 == 0) | (d7 == d))
    base = old("walks")[0]["policies"][0]
    assert (d7 > 0).sum() == base["prior"][0]
    assert stats(d - p) == base["regrets"]
    assert np.all((wins + blocked <= N) & (loss <= wins))
    # Already complete at seven implies unchanged path at eight.
    assert np.all((fail7 > 0) | ((n7 == n) & (a7 == a) & (b7 == b) & (c7 == c)))
    full = fail7 == N
    some = (fail7 > 0) & ~full
    which = [
        n.argmax(),
        (b - a).argmax(),
        (hi - lo).argmax(),
        (b - p).argmax(),
        (hi - p).argmax(),
        peak.argmax(),
        loss.argmax(),
        wins.argmax(),
    ]
    for v in (full, some, wins == 0, blocked > 0, loss > 0):
        which.extend(np.flatnonzero(v)[:2].tolist())
    varying = rows[a < b][:, [0, 11, 12, 13, 14]].tolist()
    assert np.array_equal(total - regained, floor_price)
    assert np.all(floor_work <= raw_work)
    return {
        "stop": {
            "maximum": int(floor_peak.max()),
            "case": rows[floor_peak.argmax()].tolist(),
            "over": int((floor_peak > 2048).sum()),
            "canonical": [int(canonical_work.sum()), int(canonical_cost.sum())],
            "totals": [
                int(v.sum()) for v in (floor_work, floor_price, raw_work, regained)
            ],
        },
        "programs": len(k),
        "words": N * len(k),
        "depth_seven": [
            int(full.sum()),
            int(some.sum()),
            int(fail7.sum()),
            stats(fail7),
            int(z7.sum()),
            int(n7.sum()),
        ],
        "depth_eight": [int(fail8.sum()), int(z.sum()), int(n.sum()), stats(n)],
        "best_and_worst": [
            int(a.sum()),
            int(b.sum()),
            int(d.sum()),
            int(lo.sum()),
            int(hi.sum()),
        ],
        "uniform_totals": [
            int(v.sum()) for v in [p * N, c, total, work, wins, blocked, loss]
        ],
        "ranges": [stats(v) for v in (b - a, hi - lo, d - a, b - d, b - p, hi - p)],
        "fixed": [int((v == 0).sum()) for v in (b - a, hi - lo, wins, blocked, loss)],
        "panel": [rows[int(j)].tolist() for j in sorted(set(which))],
        "varying": varying,
    }


def run(times, inputs):
    p = expand(old("forests")["index"]).min(1).astype(np.int64)
    k = np.flatnonzero(p)
    return describe(census("allnames", k, "", 30, workers=5), p[k])
