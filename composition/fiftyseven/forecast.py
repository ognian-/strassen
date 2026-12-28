"""Finite displays before the second collection is disclosed."""

from functools import cache

from ..fortyseven.common import get, past
from ._displaygame import MS, bands, both, prices, solve

REQUIRES = ("calibrate",)


def threshold(cost, credit):
    # The fee counts against spend and regret. Declining is always allowed.
    base = solve(cost, 9, credit)[0]

    @cache
    def trial(f):
        return solve(cost, 9, credit, prep=f)[0]

    assert trial(70) == base
    l, r = -1, 70
    while l + 1 < r:
        m = (l + r) // 2
        if trial(m) < base:
            l = m
        else:
            r = m
    assert (l < 0 or trial(l) < base) and trial(r) == base
    return [
        credit,
        base,
        trial(0),
        l,
        trial(l) if l >= 0 else None,
        r,
        trial(r),
        trial(40),
        trial(35),
    ]


def public(cost, n, fee):
    # At time zero this pilot gives the flag for job n, before choosing
    # either activation or a pending quote. All other jobs use the pooled
    # envelope. Here its location n is named in advance.
    trials = []
    for z in range(2):
        section = list(cost[0])
        section[n] = cost[1 + z][n]
        outcome, _ = solve(tuple(section), 9, 600 - fee)
        trials.append(outcome + fee * MS)
    return max(trials)


def alternate(data, common, kind, flag):
    forced = {
        "envelopes": [
            [c, g, [n, 1 - h, b], s, a, y, j]
            for c, g, (n, h, b), s, a, y, j in data["envelopes"]
        ]
    }
    straight = prices(bands(data, common, "concurrency", kind))
    reverse = prices(bands(forced, common, "concurrency", kind))
    return tuple((straight if i % 2 == flag else reverse)[i] for i in range(9))


def pilot(data, common):
    serial, parallel = (alternate(data, common, "rectangle", i) for i in range(2))

    def merge(P, Q):
        return tuple(
            tuple(max(a, b) for a, b in zip(u, v, strict=True))
            for u, v in zip(P, Q, strict=True)
        )

    pooled = tuple(merge(u, v) for u, v in zip(serial, parallel, strict=True))
    costs = [pooled, serial, parallel]
    original = solve(pooled, 9, 600)[0]
    table = []
    for fee in (0, 35, 100, 300, 600):
        bills = [public(costs, i, fee) for i in range(9)]
        table.append([fee, bills, min(original, *bills)])
    return [original, table]


def run(times, inputs):
    data = get("calibrate", inputs)
    nominal = prices(bands(data, False, "nominal", "common"))
    old = past(56, "menugame")
    controls = []
    for mode, cases in old["modes"].items():
        credit, before, terminal, _count, _exact, head, _number, _trace = cases[1]
        assert credit == 600
        targets, premium, last, plan = both(nominal, credit, mode=mode)
        assert [x * MS for x in before] == targets and targets[-1] == terminal * MS
        assert head * MS == premium
        controls.append([mode, targets, premium, last, plan])
    variants = []
    for common in (False, True):
        for group in ("life", "concurrency"):
            for kind in ("common", "observed", "rectangle"):
                grid = bands(data, common, group, kind)
                fees = prices(grid)
                test = both(fees, 600)
                forced = both(fees, 600, refresh=True) if kind == "rectangle" else None
                variants.append([common, group, kind, test, forced])
    return {
        "controls": controls,
        "calibrated": variants,
        "advance": [threshold(nominal, b) for b in (300, 600, 900)],
        "revised": both(nominal, 600, prep=40),
        "pilot": [pilot(data, c) for c in (False, True)],
    }
