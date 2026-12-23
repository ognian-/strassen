"""An exchange rule for exact occupancies. Compare with exhaustive calendars."""

import json
from collections import Counter
from itertools import combinations, product


def schedule(slots):
    """Minimize unit starts at exact quotas with disjoint bit masks for labels."""
    expiry = {}
    due = []
    for i in reversed(range(len(slots))):
        expiry = {b: expiry.get(b, i) for b in slots[i][1]}
        due.append(expiry)
    active = set()
    cost = 0
    out = []
    for (n, A), D in zip(slots, reversed(due)):
        assert n <= len(A)
        nxt = set(sorted(A, key=lambda b: (b not in active, -D[b], b))[:n])
        cost += len(nxt - active)
        active = nxt
        out.append(sum(nxt))
    return cost, out


def small():
    from .spells import assign

    options = []
    for m in range(8):
        A = {1 << i for i in range(3) if m >> i & 1}
        for n in range(len(A) + 1):
            options.append(((n, A), [sum(t) for t in combinations(A, n)]))
    hist = Counter()
    for seq in product(options, repeat=4):
        slots = [s for s, _ in seq]
        dp = {0: 0}
        for _, q in seq:
            dp = {x: min(v + (x & ~y).bit_count() for y, v in dp.items()) for x in q}
        p, _ = schedule(slots)
        rise = sum(max(0, a - b) for (a, _), (b, _) in zip(slots, [(0, None)] + slots))
        assert p == min(dp.values()) and (p == rise) == (assign(slots)[0] is not None)
        hist[p - rise] += 1
    return sorted(hist.items())


def run(times, inputs):
    from ..fortysix.compiler import model, physical, plan
    from .common import past

    log = []
    for j, cases in json.loads((inputs / "spells.json").read_text())["controls"]:
        p = plan(past(45, "third")["cases"][j][1:])
        for cap, (t, h, d, order, b) in cases.items():
            k = int(cap)
            ops, m, _, users = model(p, 0)
            slots = []
            for i in [*order, 0]:
                V = {b for b, r in users.items() if not b & m and r & (m | 1)}
                slots.append(
                    (max(0, len(V) - k), {b for b in V if not b & ops.get(i, 0)})
                )
                if i:
                    m ^= 1 << i
            v, w = schedule(slots)
            assert v == b[1] == physical(p, order, k)[1] > h
            log.append([j, k, h, d, v, w])
    return {"small": small(), "controls": log}
