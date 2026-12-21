"""Shared arena. Ownership transfer on each scalar Walsh coefficient."""

import json

from ..twentyseven.boxes import circuits, schedule
from ..twentyseven.boxes import run as legacy
from .common import XXVI, get


def shared(seq, returns):
    # Coefficient counts include only materialized nonzero blocks.
    def blocks(row, pair=None):
        for u in range(3):
            for k in range(8):
                for b in range(1, 2 + (k % 2 == 0)):
                    ids = [
                        8 * (u == 2) + k + i + 8 * j
                        for j in range(1 + (u == 1))
                        for i in range(b)
                    ]
                    if any(row[t] or (pair and pair[t]) for t in ids):
                        yield len(ids) * (2 if pair else 1)

    singles = [sum(blocks(x)) for x in seq]
    pairs = [sum(blocks(x, y)) for x, y in zip(seq, seq[1:])]
    assert all(t <= 64 for t in singles) and all(t <= 128 for t in pairs)
    peak = [0] * 6
    trace = []
    pending = list(returns)
    prev = None
    spills = 0
    for end in range(9, len(seq) + 1):
        pool = sum(singles[end - 9 : end]) + sum(pairs[end - 9 : end - 1])

        def inside(v):
            return v and end - 9 <= abs(v) - 17 < end

        if prev and abs(prev) == end + 7:
            spills += 1

        def price(cur):
            # The next output may already have left the window upon disclosure.
            held = [x for x in [prev, cur] if x]
            extra = 16 * sum(not inside(x) for x in held)
            waiting = [v for j, v in pending if abs(v) - 16 <= end]
            all_live = held + waiting
            assert len(set(map(abs, all_live))) == len(all_live)
            shared = pool + 16 * sum(not inside(x) for x in all_live)
            val = [
                pool,
                pool + 16 * len(held),
                pool + extra,
                pool + 16 * int(bool(held)),
                shared,
                pool + 16 * len(all_live),
            ]
            for i, t in enumerate(val):
                peak[i] = max(peak[i], t)
            trace.append([end, pool, prev or 0, cur or 0, extra])
            for v in all_live:
                row = seq[abs(v) - 17]
                assert all(abs(x) == 4 for x in row) and sum(blocks(row)) == 64

        price(None)
        while pending and pending[0][0] == end:
            _, cur = pending.pop(0)
            price(cur)
            prev = cur
    assert not pending
    return dict(peak=peak, detaches=spills, trace=trace)


def run(times, inputs):
    panel = get("boxes")
    assert json.loads(json.dumps(legacy({}, XXVI))) == panel
    bank = circuits()
    out = []
    for name, r, f, k, order, n, returns, hold, control, offsets in panel["rows"]:
        seq, o, v, w, h = schedule(bank[name], r, f, k)
        assert [o, v, w, h] == [order, n, returns, hold] and returns[0][0] >= 9
        record = shared(seq, returns)
        assert record["peak"][0] == control["peak"]
        out.append([name, r, f, k, record])
    return dict(control=panel["control"], rows=out)
