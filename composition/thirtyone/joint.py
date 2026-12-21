"""Which deadlines admit a single saved schedule? Local missing faces."""

import json
from functools import reduce
from itertools import combinations
from operator import and_

from ..persistence_pilot import homology
from ..twentyeight.steering import live, verify
from ..twentynine.boundary import c
from .common import earlier
from .schedules import interleave, reverse
from .walsh import w


def prices(times, names):
    # Deadlines for a labelled operation are its own best time plus slack.
    # A vertex supports the schedules which meet this deadline.
    first = list(map(min, zip(*times)))
    row = []
    for h in range(1 + max(t - f for r in times for t, f in zip(r, first))):
        sets = [
            sum(1 << j for j, t in enumerate(col) if t <= first[i] + h)
            for i, col in enumerate(zip(*times))
        ]
        pairs = [
            (i, j) for i, j in combinations(range(len(names)), 2) if sets[i] & sets[j]
        ]
        missing = []
        for i, j, k in combinations(range(len(names)), 3):
            a, b, d = sets[i], sets[j], sets[k]
            if a & b and b & d and a & d and not a & b & d:
                missing.append(
                    [
                        i,
                        j,
                        k,
                        *[(v & -v).bit_length() - 1 for v in (a & b, b & d, a & d)],
                    ]
                )
        row.append(
            [
                h,
                len(pairs),
                len(missing),
                missing[:1],
                homology(len(names), set(pairs), set(pairs))[0],
                reduce(and_, sets),
            ]
        )
    return dict(names=names, times=times, counts=row)


def run(times, inputs):
    def get(n):
        return json.loads((inputs / (n + ".json")).read_text())

    walsh = []
    for record, panel in zip(w.examples(), get("walsh"), strict=True):
        # The three target wires and every later operation have the
        # same signed value across all alternatives in one panel.
        ids = range(record["mixed"][3], len(record["ops"]) + 17)
        orders = panel["orders"]
        names = [j for j in ids if len({v.index(j) for v in orders}) > 1]
        walsh.append(prices([[v.index(j) + 1 for j in names] for v in orders], names))
    eml = get("eml")
    assert len(eml) == 48 and all(v[3] == 37 - v[1] for v in eml)
    schedules = get("schedules")
    peak, idx, pos, plan = schedules["example"]
    verify(plan)
    assert live(plan) == peak
    rows, inv, b, n, proof = earlier("boundary")["winners"][idx]
    row = c.get("compiler", c.XXV)["records"][pos]
    base, slots = c.make(list(c.blocks()), row)
    choices = []
    labels = None
    for flip in range(2):
        marks, original = reverse(base, slots, proof, flip)
        for rev in range(2):
            v = interleave(original, marks[1], rev)
            verify(v)
            products = [(abs(a), abs(b)) for op, a, b in original["ops"] if op == "*"]
            # Use signed normalized input forms to name products across orders.
            values = [()] + [tuple(int(i == j) for i in range(18)) for j in range(18)]
            stamps = {}
            for j, (op, a, b) in enumerate(v["ops"], 1):

                def read(t):
                    return tuple(x if t > 0 else -x for x in values[abs(t)])

                if op == "*":
                    stamps[read(a), read(b)] = j
                    values.append(())
                else:
                    values.append(tuple(x + y for x, y in zip(read(a), read(b))))
            assert len(stamps) == len(products)
            if labels is None:
                labels = sorted(stamps)
            choices.append([live(v), [stamps[k] for k in labels]])
    group = []
    for h in sorted({z for z, _ in choices}):
        group.append(
            [h, prices([v for z, v in choices if z <= h], list(range(len(labels))))]
        )
    return dict(
        walsh=walsh,
        compiler=group,
        products=labels,
        eml=[[h, sum(r[3] <= h for r in eml)] for h in (35, 36, 37)],
    )
