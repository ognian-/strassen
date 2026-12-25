"""The complete price of any choice of clearable bits on edited unions."""

from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..twentyfive.harmonics import arguments
from .common import past

FIELDS = ("error", "actual", "ties", "left")


def surface(cost):
    n = len(cost).bit_length() - 1
    m = np.arange(1 << n)
    pop = np.array([i.bit_count() for i in range(len(cost))])
    prefix = np.zeros(len(cost), dtype=np.int64)
    prev = prefix.copy()
    bins = []
    seeds = []
    coef = cost.copy()
    for i in range(n):
        X = coef.reshape(-1, 2, 1 << i)
        X[:, 1] -= X[:, 0]
    for k in range(n + 1):
        ids = m[pop == k]
        y = cost[ids]
        hist = coef[ids]
        bins.append(
            [int(y.min()), int(ids[y.argmin()]), int(y.max()), int(ids[y.argmax()])]
        )
        seeds.append([int(hist.min()), int(hist.max()), int((hist != 0).sum())])
        if k == 0:
            prefix[0] = cost[0]
            continue
        r = np.array(
            [np.where(ids & 1 << i, prefix[ids ^ 1 << i], 2**54) for i in range(n)]
        )
        prev[ids] = r.argmin(axis=0)
        prefix[ids] = cost[ids] + r.min(axis=0)
        assert np.all(
            cost[ids]
            >= np.where(
                ids & (1 << np.arange(n)[:, None]),
                cost[ids ^ (1 << np.arange(n)[:, None])],
                0,
            ).max(axis=0)
        )
    path = []
    t = len(cost) - 1
    while t:
        j = int(prev[t])
        path.append(j)
        t ^= 1 << j
    greedy = []
    g = int(cost[0])
    for _ in range(n):
        u, j = min((int(cost[t | 1 << j]), j) for j in range(n) if not t & 1 << j)
        g += u
        t |= 1 << j
        greedy.append(j)
    local = []
    for i in range(n):
        for j in range(i):
            w = (1 << i) | (1 << j)
            local.append([int(coef[w]), w])
    return {
        "layer": bins,
        "mobius": seeds,
        "pair": [min(local), max(local)],
        "single": [int(cost[1 << i] - cost[0]) for i in range(n)],
        "chain": [int(prefix[-1]), path[::-1], sum(row[0] for row in bins), g, greedy],
    }


def run(times, inputs):
    hist = past(24, "union")["menus"]
    with TemporaryDirectory() as d:
        path = Path(d) / "states"
        check_output(
            ["g++", "-O3", "-std=c++20", Path(__file__).with_suffix(".cpp"), "-o", path]
        )
        raw = check_output([path], input=arguments()[1].encode())
    data = np.fromstring(raw, sep=" ", dtype=np.int64).reshape(24, 4, 3, -1)
    records = []
    for ix, G in enumerate(data):
        log = []
        for f, (live, types, cost) in zip(FIELDS, G, strict=True):
            assert [int(cost[0]), int(cost[-1]), len(set(live)), int(live[0])] == hist[
                ix
            ][f]
            assert cost[-1] == types[0] * 2 ** int(live[0]).bit_count()
            log.append(surface(cost))
        records.append(log)
    combined = data[:, :, 2, :].sum(axis=0)
    return {
        "checksum": sha256(raw).hexdigest(),
        "order": FIELDS,
        "overall": {k: surface(z) for k, z in zip(FIELDS, combined, strict=True)},
        "each": records,
    }
