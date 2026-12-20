"""Signed normalization at every precision, with exact integer replay."""

import json
from itertools import product
from ..twentyfive.lifts import family, c, run as replay
from .common import get


def signed(t, m):
    return tuple(
        tuple(tuple(-1 if x == m - 1 else x for x in v) for v in term) for term in t
    )


def run(times, inputs):
    panel = get("lifts")
    fresh = replay(times, inputs)
    assert json.loads(json.dumps(fresh)) == panel
    rows = []
    for i, (_, a) in enumerate(panel["186"]):
        if "pair" not in a:
            continue
        row, p = a["exact"], a["pair"]
        base = c.replay(c.SHAPE, row)
        out = []
        for level in range(2, 7):
            m = 1 << level
            hits = []
            for u, v in product(range(0, m, 2), repeat=2):
                t = signed(family(row, p, u, v, m), m)
                if any(abs(x) > 1 for h in p for col in t[h] for x in col):
                    continue
                flips = [
                    [h, j, k]
                    for h in p
                    for j, b in enumerate(t[h])
                    for k, x in enumerate(b)
                    if row[h][j][k] != x
                ]
                hits.append([u, v, flips, c.replay(c.SHAPE, t) == base])
            out.append(hits)
        rows.append(dict(recipe=i, levels=out, pair=p))
    return dict(recipes=rows, duals=panel["61"])
