"""Actual last suffix layers with a shared signed-label distance certificate."""

import itertools
import json

from ..fortyfive.exchange import run as physical
from .common import old, past
from .restarts import system

GROUP = 3 + 27 + 22 + 25 + 2 * 32


def summary(L, h):
    n, peak, fee = L[:3]
    assert peak == 5 * n and peak + 16464 <= 262144
    direct = L[3:30]
    skip = L[30:52]
    assert all(t > 0 for t in direct[:h]) and not any(direct[h:])
    block = [L[52 + j * 5 : 57 + j * 5] for j in range(5)]
    assert not any(any(r) for r in block[h - 22 :])
    H = block[: h - 22]
    assert all(
        0 <= paths <= requests <= 8 * paths and 0 <= wins <= reads <= 2 * requests
        for _, requests, paths, reads, wins in H
    )
    assert all(
        a[1] <= b[1] and a[2] <= b[2] and a[3] <= b[3] for a, b in itertools.pairwise(H)
    )
    packed = []
    for j in (0, 1):
        offset = 77 + 32 * j
        p, t = L[offset : offset + 2]
        assert p <= 1048576 and t > 0
        T = [L[offset + 2 + i * 6 : offset + 8 + i * 6] for i in range(5)]
        assert not any(any(r) for r in T[h - 22 :])
        wd = paid = 0
        for work, x, c, r, pos, neg in T[: h - 22]:
            assert wd + x == min(paid // 4 if j else 8 * n, 8 * n)
            wd += x
            paid += 8 * n - pos - neg
            assert pos + neg <= wd and r + c <= x and work > 0
        packed.append([p, t, T[: h - 22]])
    return [n, direct[:h], skip, [peak, fee, H], packed]


def run(times, inputs):
    logs = []
    start = system()
    trial = physical(
        times,
        inputs,
        margin=0,
        directory="fiftyfour/tail",
        tight=True,
        fifth=logs,
        depth=6,
        counters=11 + 2 * GROUP,
        prefix_limit=None,
    )
    end = system()
    assert json.loads(json.dumps(trial)) == past(50, "exchange")["results"]
    graphs = []
    for (case, n, m, *r), (key, rounds, G) in zip(logs, old("exchange"), strict=True):
        assert (
            len(r) == 2 * GROUP + 10
            and n == 18750
            and m == rounds
            and m in (23, 27)
            and list(case) == key
        )
        assert r[1] == 3 * 16464 and min(r[2:10]) == 28
        B = [summary(r[10 + i * GROUP : 10 + (i + 1) * GROUP], m) for i in (0, 1)]
        assert [x[0] for x in B] == [3750, 15000]
        graphs.append([key, m, r[:10], B])
    return {"graphs": graphs, "start": start, "end": end}
