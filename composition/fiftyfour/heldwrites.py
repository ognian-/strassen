"""Exact single-issue live peaks when remote delivery can reuse a register."""

import json
from pathlib import Path

from ..fiftythree._loads import MASK, physical
from ..fiftythree.barriers import loads
from ..fiftytwo._torus import graph
from ._held import possible
from .tripleslots import audit, expand, stock


def verify(p, n, events, pi):
    sides, E = graph(1)
    T = stock(sides, E, p)
    change = dict(events)
    assert len(change) == 2 * n == len(events)
    paid = sorted(set(change.values()))
    assert len(paid) == n
    base = expand(T, 8, [], E)
    slots = expand(T, 8, paid, E)
    ref = sorted(x for x in slots for _ in slots[x])
    assert sorted(pi) == list(range(len(ref)))
    W = [ref[j] for j in pi]
    audit(T, 8, paid, E, W, 1)
    active = {}
    closed = set()
    peaks = [0, 0, 0]
    reuse = []
    for i, (h, m) in enumerate(zip(list(loads(W))[:-1], W, strict=True)):
        e = change.get(i)
        remote = e in active
        v = h + len(active)
        peaks = [
            max(peaks[0], v + 1),
            max(peaks[1], v + int(not remote)),
            max(peaks[2], len(active)),
        ]
        if e is None:
            base[m].popleft()
            continue
        a, b, c = E[e]
        x, y = MASK[c] << (12 * a), MASK[c] << (12 * b)
        assert e not in closed and m in (x, y)
        if remote:
            # No evaluation here. Consume the very same product and
            # demonstrate disjoint coverage of the original output.
            assert active.pop(e) == m
            closed.add(e)
            reuse.append([i, h, v - h, e])
        else:
            base[x | y].popleft()
            active[e] = x ^ y ^ m
    assert not active and len(closed) == n and not any(base.values())
    return [*peaks, reuse]


def run(times, inputs):
    S, E = graph(1)
    data = json.loads(Path(__file__).with_name("_hold_orders.json").read_text())
    Q = {(p, h): verify(p, h, events, pi) for p, h, events, pi in data}
    assert sorted(Q) == [
        (p, h) for p in range(3) for h in range(1, 7) if p == 2 or h != 5
    ]
    R = []
    for p in range(3):
        A = physical(S, E, p)
        log = []
        # The cost is nonincreasing with the allowed number of waits.
        # One reverse failure certifies each of the first four levels.
        for h, B in [(1, 13), (2, 12), (3, 11), (4, 10), (12, 9)]:
            N, word = possible(A, E, B, h, "reverse")
            assert word is None
            log.append(["reverse", h, B, N, word])
        # Five can distinguish the conventions. Check complementary
        # projections and the dedicated-slot exception.
        for mode in ("forward", "reverse", "fixed"):
            N, word = possible(A, E, 10, 5, mode)
            assert (word is not None) == (
                mode != "fixed" and (p == 2 or (p == 0 and mode == "reverse"))
            )
            log.append([mode, 5, 10, N, word])
        N, word = possible(A, E, 13, 1, "forward")
        assert word is not None
        log.append(["forward", 1, 13, N, word])
        control = possible(A, E, 10, 6, "reverse")
        assert control[1] is not None
        log.append(["reverse", 6, 10, *control])
        U = [[h, *Q[p, h]] for h in range(1, 7) if (p, h) in Q]
        assert [x[1] for x in U] == [15 - row[0] + int(row[0] >= 5) for row in U]
        assert [x[2] for x in U] == [max(10, 15 - row[0]) for row in U]
        R.append({"policy": p, "upper": U, "necessity": log})
    return {"results": R}
