"""Do several usable order ideals belong to one physical schedule?"""

import itertools
from collections import defaultdict

from ..fiftysix.highroute import next_step
from ..fiftysix.itinerary import setup, walk
from ..fiftysix.rebase import evaluate
from ..fortyseven.common import get
from ._traces import prerequisites
from .closing import witness
from .jointpeak import record

REQUIRES = ("allreturns",)


PAIR = [
    10,
    11,
    13,
    12,
    14,
    13,
    5,
    4,
    12,
    6,
    14,
    5,
    13,
    3,
    4,
    12,
    5,
    13,
    12,
    4,
    11,
    12,
    11,
    4,
    5,
    13,
    14,
    12,
    4,
    5,
    6,
    3,
    12,
    4,
    5,
    13,
    14,
    12,
    13,
    11,
    10,
    12,
]


def optim(m, w, splits):
    """Complete chain test and exact minimax cost for all the designated starts."""
    if any(a & ~b for a, b in itertools.pairwise(splits)):
        return None
    needs = list(prerequisites(m, w))
    n = 2 * m
    home = tuple(range(n))
    cap = 0
    data = []
    for z in [0, *splits]:
        assert 0 <= z < (1 << len(w)) - 1
        p, h = home, 0
        for k, a in enumerate(w):
            if z >> k & 1:
                assert not needs[k] & ~z
                p, h = next_step(p, a, h)
        cap = max(cap, h)
        data.append((tuple(p.index(j) for j in home), h))
    assert len(set(data)) == len(data)
    dp = {0: (cap, (), tuple(data))}
    for t in range(len(w)):
        nxt = {}
        goal = next((x for x in splits if x.bit_count() > t), (1 << len(w)) - 1)
        for mask, (peak, path, views) in dp.items():
            for j, u in enumerate(w):
                if not goal >> j & 1 or mask >> j & 1 or needs[j] & ~mask:
                    continue
                new = mask | (1 << j)
                moved = tuple(next_step(p, u, h) for p, h in views)
                value = max([peak, *[a[1] for a in moved]])
                item = value, path + (u,), moved
                if new not in nxt or item[:2] < nxt[new][:2]:
                    nxt[new] = item
        dp = nxt
    ((fee, path, moved),) = dp.values()
    assert moved == tuple(data)
    return fee, list(path)


def inspect(word, marks):
    rows = setup(8)[3]
    marks = sorted(marks, key=int.bit_count)
    both = optim(8, word, marks)
    plans = []
    for part in [[m] for m in marks] + ([marks] if both else []):
        fee, path = optim(8, word, part)
        dates = [0, *[a.bit_count() for a in part]]
        views = [witness(8, path[j:] + path[:j], fee) for j in dates]
        assert max(v["height"] for v in views) == fee
        assert all(v["index"] for v in views)
        positions = [tuple(range(16)), *[s[-1] for s in walk(8, rows, path)]]
        assert len({positions[k] for k in dates}) == len(dates)
        check = [list(evaluate(8, path[j:] + path[:j], rows)) for j in dates]
        assert all(
            z[1] == 30 and z[3] == v["index"] for z, v in zip(check, views, strict=True)
        )
        plans.append({"price": fee, "dates": dates, "word": path, "readings": check})
    return {
        "trace": list(word),
        "splits": marks,
        "simultaneous": bool(both),
        "plans": plans,
    }


def run(times, inputs):
    traces = defaultdict(list)
    for mask, *w in get("allreturns", inputs)["sixteen"]["options"]:
        traces[tuple(w)].append(mask)
    cases = [inspect(w, t) for w, t in traces.items() if len(t) > 1]
    pair = record(8, PAIR, 41, 14)
    assert all(v["index"] == 1 for v in pair)
    return {"choices": len(traces), "cases": cases, "both": pair}
