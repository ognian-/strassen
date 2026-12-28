"""Turn abstract intersections into physical continuations at fixed public dates."""

import json
from itertools import count, product
from math import isqrt
from pathlib import Path

from ..fiftyfive.ringhistory import address, allrows, observations
from ..lv_pilot.radius import guard, path, radius, word

REQUIRES = ("radialjoins",)
PUBLIC = (3, 2)
TARGET = (1, 3, 0)


def masks(rows):
    return [
        [
            j
            for j, v in enumerate(rows)
            if all(v[i] == h for i, h in enumerate(TARGET) if k >> i & 1)
        ]
        for k in range(8)
    ]


def legacy():
    prefix = (0,) * 4
    _, body, T, special = allrows(prefix, False, 2, 4)
    large = sorted(v[2:] for v in body if v[:2] == PUBLIC)
    rare = sorted(v[2:] for v in special if v[:2] == PUBLIC)
    unique = [
        x
        for x in range(32, T + 1, 16)
        if observations(x, 4, False, 2, 4) == PUBLIC + rare[0]
    ]
    assert unique == [32]
    branches = []
    for suffix in ((0,), (1,), *((0, 1) * i for i in range(1, 5))):
        w = prefix + suffix
        target = set(large)
        starts = {}
        step = 1 << len(w)
        n = address(w) or step
        while target:
            v = observations(n, 4, False, 2, 4)
            if v and v[:2] == PUBLIC and v[2:] in target and min(path(n, len(w))) >= 2:
                target.remove(v[2:])
                assert word(n, len(w)) == w
                starts[v[2:]] = n
            n += step
        branches.append([suffix, guard(w), [starts[t] for t in large]])
    return {
        "rows": large + rare,
        "scan": T,
        "exception": unique,
        "before": masks(large + rare),
        "after": masks(large),
        "branches": branches,
    }


def lift(x, attempt, L):
    H = (1 << (12 * L)) + attempt * (1 << (L + 1))
    unit = 4**L
    return x + 4 * H * H + (isqrt(16 * H * H * (x + 1)) // unit + 1) * unit


def simultaneous(x, L):
    for i in count():
        n = lift(x, i, L)
        t = (3 * n + 1, (3 * n + 1) // 2, (9 * n + 5) // 2)
        if all(radius(y, c) % 4 == 0 for y, c in product(t, (1, 2))):
            return i, n


def run(times, inputs):
    panel = json.loads((Path(inputs) / "radialjoins.json").read_text())
    row = panel["assignment"]
    L = len(row)
    data = []
    for i, x in panel["delete"]:
        if i == 0:
            continue
        j, n = simultaneous(x, L)
        assert all(word(n, 2 * L))
        for c, ordinary in product((1, 2), (False, True)):
            h = 4 if ordinary else 2
            v = observations(n, h * (L - 1), ordinary, c, 4)
            assert v[:h] == (row[0],) + (0,) * (h - 1)
            assert [i] == [
                k for k, p in enumerate(row) if p is not None and v[h * k] != p
            ]
        data.append([i, j, str(n)])
    return {"older": legacy(), "hidden": len(data), "public": row[0], "lifts": data}
