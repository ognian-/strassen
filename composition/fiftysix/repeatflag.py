"""One private shared latch, three transport grammars and two repeat tariffs."""

from collections import Counter
from fractions import Fraction as Q
from random import Random

from ..fiftyfour._centertariff import devices
from ..fiftyfour.common import past
from ..liv_pilot.shells import panel


def send(calls, mask, loss):
    """Enumerate both protocols and reconstruct each acquired bit."""
    old = None
    symbols = Counter()
    for j, (x, _, _) in enumerate(calls):
        h = mask >> x & 1
        word = h if old is None else old ^ h
        symbol = str(h) if old != h else "="
        symbols[symbol] += 1
        assert h == (word if old is None else old ^ word)
        assert h == (old if symbol == "=" else int(symbol))
        if loss != "hint" or j:
            old = h
    return [symbols[k] for k in "01="]


def tariff(rows):
    # All endpoints where the minimum of affine bills changes, plus 0 and 1.
    cuts = {Q(0), Q(1)}
    for a, b in rows.values():
        for c, d in rows.values():
            if b != d:
                t = (c - a) / (b - d)
                if 0 < t < 1 and a + t * b == min(x + t * y for x, y in rows.values()):
                    cuts.add(t)

    def at(t):
        values = {tag: a + b * t for tag, (a, b) in rows.items()}
        return [
            str(t),
            str(min(values.values())),
            sorted(k for k, v in values.items() if v == min(values.values())),
        ]

    return [at(t) for t in sorted(cuts)]


def replay(calls, menu, loss, previous):
    ref = min(Q(r["prefix"]) for r in previous["plain"].values())
    rows = {"no_latch": (ref, 0)}
    flat = rows.copy()
    codes = {}
    for tag, (mask, *_) in menu.items():
        a, b, c = send(calls, mask, loss)
        bill = previous["private"][tag]
        assert a + b == bill["attempts"] and a + b + c == bill["acquisitions"] == 992
        assert c == bill["reuse"] and a + b == bill["writes"] + int(loss == "hint")
        base = Q(bill["shared"])
        assert base + 992 == Q(bill["prefix"]) > ref
        assert base + a + b == Q(bill["pulse"])
        codes[tag] = [[a, b, c], 992, 1984 - max(a, b, c)]
        rows[tag] = (base + a + b, c)
        flat[tag] = (base + a + b, bill["checks"])
    return {"symbols": codes, "repeat": tariff(rows), "poll": tariff(flat)}


def run(times, inputs):
    prev = past(55, "privatelatch")
    masks = past(54, "centerprice")["profiles"]
    board = panel(False)
    calls = [
        (x, y - 1, r)
        for r, row in enumerate(board)
        for x, S in enumerate(row)
        for y in S
    ]
    traces = [sorted(calls), sorted(calls, key=lambda z: (z[1], z[0])), calls[:]]
    Random(55701).shuffle(traces[-1])
    # Each row of the previous data is one connected component.
    active = []
    for row in board:
        m = sum(1 << x for x, t in enumerate(row) if t)
        assert all(m & v[0] and m & ~v[0] for v in masks)
        active.append(m)
    assert [t[0][0] for t in prev["columns"]["components"] if len(t) == 1] == active
    return {
        "masks": len(masks),
        "active": active,
        "trials": {
            mode: {
                loss: [
                    replay(t, devices(mode == "transient"), loss, v)
                    for t, v in zip(traces, prior, strict=True)
                ]
                for loss, prior in prev[mode].items()
            }
            for mode in ("reliable", "transient")
        },
    }
