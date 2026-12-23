"""Minimum openings along either saved physical order, at the exact cut floors."""

import json
from functools import cache
from itertools import combinations
from pathlib import Path

from _records import R

from composition.fortyfour.compiler import c
from composition.thirtyfour.compiler import model

r = json.loads((R / "replay.json").read_text())
plan = r["program"]
ops, full, _, users = model(plan, 0)


def optimize(order, capacity):
    c.replay(plan, order)
    left = full
    previous = {0: (0, [])}
    bill = 0
    for i in [*order, 0]:
        live = [b for b, h in users.items() if not b & left and h & (left | 1)]
        assert len(live) <= 17
        demand = max(0, len(live) - capacity)
        bill += demand
        candidates = [b for b in live if not b & ops.get(i, 0)]
        options = [sum(p) for p in combinations(candidates, demand)]
        # Every absent value at a full cut must avoid the next operands.
        nxt = {}
        for mask in options:
            score, path = min(
                (s + (mask & ~prev).bit_count(), p) for prev, (s, p) in previous.items()
            )
            nxt[mask] = (score, path + [mask])
        previous = nxt
        if i:
            assert left >> i & 1 and not left & ops[i]
            left ^= 1 << i
    assert left == 0
    openings, masks = previous[0]
    assert sum(m.bit_count() for m in masks) == bill
    assert sum((m & ~p).bit_count() for m, p in zip(masks, [0] + masks)) == openings
    return [bill, openings, masks]


out = []
for x in r["records"]:
    order = [i for i, m in x["trials"][-1][-1][-1]]
    out.append(dict(order=order, results=[optimize(order, n) for n in (14, 15)]))


@cache
def best(left):
    if not left:
        return (0, ())
    load = sum(1 for b, h in users.items() if not b & left and h & (left | 1))
    if load > 17:
        return (999, ())
    (val, path), i = min(
        (best(left ^ (1 << i)), i)
        for i, op in ops.items()
        if left >> i & 1 and not op & left
    )
    return (val + max(0, load - 14) + max(0, load - 15), (i, *path))


val, path = best(full)
assert val == 81
p = Path(__file__).parent
options = []
for name in ["panel", "fresh"]:
    rows = json.loads((R / (name + ".json")).read_text())["records"]
    options.extend((sum(v[-1][1:]), name, int(j)) for j, (_, _, v) in rows.items() if v)
assert [o for o in options if o[0] < 81] == [(80, "fresh", 7)]
assert sum(r[0] for r in out[0]["results"]) == val
print(json.dumps(dict(orders=out, common_floor=val, first_order=out[0]["order"])))
