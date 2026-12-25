"""Physical exchange with two-byte indices paid on completed map lookups."""

import json
from itertools import accumulate

from ..fortyfive.exchange import run as physical
from .common import old, past
from .restarts import system

CAPS = (262144, 1048576)
H = (2, 12, 20, 40)
WIDTH = 10 + 80 + 2 * 48 + 4 * 244


def prefix(data, n, cap, gradual):
    limit, peak, slots, setup = data[:4]
    assert limit == min(n * 8, cap // 4) and slots == min(
        65535, (cap - 2 * limit) // 16
    )
    assert 0 < peak <= cap and setup > 0
    installed = paid = filled = 0
    rows = []
    for j in range(40):
        work, buy, fail, take, pos, neg = data[4 + 6 * j : 10 + 6 * j]
        assert min(work, buy, fail, take, pos, neg) >= 0
        assert buy >= fail + take
        assert installed + buy == min(limit, paid // 4 if gradual else limit)
        installed += buy
        assert 0 <= pos + neg <= installed
        paid += 8 * n - pos - neg
        filled += take
        assert filled <= slots and filled <= installed
        rows.append([work, buy, fail, take, pos, neg])
    assert installed == limit
    return [[limit, peak, slots, setup], rows]


def prior(setup, plain, derived, sample):
    tiny, direct, install, use = sample
    x = sum(plain[:2])
    y = sum(derived[:2])
    ans = []
    for h in H:
        A = sum(plain[:h])
        B = sum(derived[:h])
        buy = h * (x - y) > 2 * setup
        test = bool(tiny and (h - 2) * (direct - use) > 2 * install)
        full = setup + (x + B if buy else y + A)
        small = install + direct + use + (setup + B if test else A)
        ans.append([h, A, setup + B, buy, full, test, small])
    return ans


def compare(r, legacy):
    n, probe, *_ = r
    sample = r[2:10]
    P = r[10:50]
    Q = r[50:90]
    assert Q[:20] == Q[20:]
    assert n == legacy[0] and sample[:4] == legacy[8:12]
    assert [sum(Q[:h]) for h in H[:3]] == legacy[5:8]
    survey = [sample[3], probe, sample[4], sample[5]]
    out = []
    for i, cap in enumerate(CAPS):
        s = r[90 + 48 * i : 138 + 48 * i]
        assert s[:4] == legacy[16 + i * 8 : 20 + i * 8]
        assert not any(s[5:8])
        M = [["sorted", s[:5], s[8:], prior(s[4], P, s[8:], survey)]]
        for j in range(2):
            lo = 186 + (2 * i + j) * 244
            config, log = prefix(r[lo : lo + 244], n, cap, j)
            V = [z[0] for z in log]
            M.append(
                [
                    "wait" if j else "install",
                    config,
                    log,
                    prior(config[-1], P, V, survey),
                ]
            )
        assert list(accumulate(r[1] for r in M[1][2]))[-1] == M[1][1][0]
        out.append([cap, M])
    return [n, [probe, *sample[:6]], P, Q, out]


def run(times, inputs):
    logs = []
    start = system()
    trial = physical(
        times,
        inputs,
        margin=0,
        directory="fiftyfour",
        tight=True,
        fifth=logs,
        depth=6,
        counters=1 + 2 * WIDTH,
        prefix_limit=None,
    )
    end = system()
    assert json.loads(json.dumps(trial)) == past(50, "exchange")["results"]
    graphs = []
    for (case, n, m, *r), (key, rounds, G) in zip(logs, old("exchange"), strict=True):
        assert (
            len(r) == 2 * WIDTH
            and n == 18750
            and m == rounds >= 20
            and list(case) == key
        )
        B = [compare(r[WIDTH * i : WIDTH * (i + 1)], T) for i, (T, _) in enumerate(G)]
        assert [x[0] for x in B] == [3750, 15000]
        graphs.append([key, m, B])
    return {"graphs": graphs, "start": start, "end": end}
