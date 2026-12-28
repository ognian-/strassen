"""Price envelopes for every Pascal length pair, with physical feasible schedules."""

from itertools import chain
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyfour._pascalstates import body, check, native, variants
from ..fiftyfour.common import past
from ..fiftyfour.pascaldata import unpack

FEES = (0, 4, 16, 64)


def ranges(n):
    # All pairs with at least one feasible schedule. Intervals inclusive.
    def interval(c):
        return (n + c - 1) // c, n if c == 1 else (n - 1) // (c - 1)

    for k in range(1, 49):
        B = interval(k)
        for K in range(k, 49):
            x, y = interval(K)
            if K == 48:
                x = 1
            q = (y - x + 1) * (B[1] - B[0] + 1)
            if k == K:
                m = B[1] - B[0] + 1
                q -= m * (m + 1) // 2
            if q:
                yield k, K, x, q


def bounds(n, d, incumbent, mode):
    total = ruled = 0
    best = None
    priced = {}
    for k, K, amin, q in ranges(n):
        extra = 0
        if mode == 2:
            extra = amin * sum(3 * j % 8 > 5 for j in range(k - 1))
            if amin > 1:
                extra += 2 * max(k - 2, 0)
        t = max(x - 64 * fee * K for fee, x in zip(FEES, d, strict=True))
        bill = extra + (8 + 4 * ((t + 255) // 256) if mode == 0 else 9 + (t + 63) // 64)
        total += q
        ruled += q * (bill >= incumbent)
        best = bill if best is None else min(best, bill)
        priced[K] = min(bill, priced.get(K, bill))
    m = (n + 47) // 48 - 1
    assert total == (n * (n - 1) - m * (m - 1)) // 2 and best <= incumbent
    return [best, ruled, total, sorted(priced.items())]


def verify(f, X, a, b, c, k, row, mode):
    B = [row[i : i + 5] for i in range(0, len(row), 5)]
    assert (
        len(B) == k <= 48
        and all(h in (a, b) for h, *_ in B[:-1])
        and 0 < B[-1][0] <= b
        and sum(h for h, *_ in B) == len(X)
    )
    states = [q for _, q, *_ in B]
    w = [[h, u, v, e] for h, q, u, v, e in B]
    plan = a, b, c, w
    raw = body(X, states, plan)
    data = variants(raw, plan, states, "own" if mode == 2 else "select", pin=mode != 2)
    order = (np.array([len(X)], np.int32), np.arange(len(X), dtype=np.uint16))
    got, ledger, flags = check(f, data, int(mode == 2), order)
    assert np.array_equal(got, np.array(X)[:, :2]) and body(got, states, plan) == raw
    assert flags == sum(1 << j for j, (h, *_) in enumerate(B[:-1]) if h == b)
    words, replays = map(int, ledger[:, [1, 8]].sum(axis=0))
    assert c == len(data) + (mode > 0) * words + (mode == 2) * replays
    return [a, b, c, len(data), words, replays, B]


def run(times, inputs):
    S = list(unpack(past(54, "pascaldata")))
    old = past(55, "sloperefit")["files"]
    args = []
    for (_, _, X), q in zip(S, old, strict=True):
        args.append(len(X))
        args.extend(chain.from_iterable(v[:2] for v in X))
        args.extend(chain.from_iterable(r["plan"][:2] for r in q["fits"][1::2]))
    with TemporaryDirectory() as d:
        path = Path(d) / "rangecost"
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                Path(__file__).with_name("_rangeprices.cpp"),
                "-o",
                path,
            ]
        )
        data = iter(
            check_output([path], text=True, input=" ".join(map(str, args))).splitlines()
        )
        f = native(d)
        files = []

        def read():
            return list(map(int, next(data).split()))

        for (_, _, X), q in zip(S, old, strict=True):
            raw = read()
            work = read()
            rows = []
            for i, r in enumerate(q["fits"][1::2]):
                a, b, c, k, *row = read()
                p = verify(f, X, a, b, c, k, row, i)
                assert c <= r["cost"]
                v = raw[4 * i : 4 * i + 4]
                lower = bounds(len(X), v, c, i)
                assert lower[0] >= q["search"][3 + (i > 0)]
                rows.append({"prices": v, "fit": p, "floor": lower})
            files.append({"n": len(X), "work": work, "rows": rows})
        assert next(data, None) is None
        return {"fees": FEES, "files": files}
