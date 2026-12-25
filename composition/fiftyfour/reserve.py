"""Shortest reversals from a larger balance on literal scheduled swaps."""

from collections import Counter

from ..fortyfive.steering import past, schedules
from ._steer import Reader
from .steertapes import profile


def challenge(plan, cut, h, extra, inside):
    if extra:
        a, b = Reader(8, 8, True), Reader(8, 8)
        row = [
            [],
            [],
            [],
            [12, 12],
            [1, 1, 3, 3, 6, 6, 1, 1, 3] if inside else [12] * 9,
        ]
    else:
        a, b = Reader(8, 8), Reader(8, 16)
        row = [[], [], [1, 6] if inside else [12, 12]]
    logs = []
    last = None
    for writes in row:
        for i in writes:
            u, v = h[i - 1 : i + 1]
            assert (u <= cut) == (v <= cut) and u not in map(
                abs, plan["ops"][v - 19][1:]
            )
            h[i - 1], h[i] = v, u
        V = profile(plan, h)
        if last:
            assert all(i in writes or last[i] == z for i, z in enumerate(V))
        last = V
        x = a.serve(writes, V)
        y = b.serve(writes, V)
        logs.append([writes, a.reserve, b.reserve, list(x), list(y)])
    assert all(r[3][9] == r[4][9] for r in logs[:-1])
    assert b.score - a.score == (1 if inside else -6)
    return logs


def run(times, inputs):
    result = []
    for extra in (False, True):
        for inside in (False, True):
            samples = Counter()
            for (_, cut, p), src in zip(schedules(), past(32, "peak"), strict=True):
                V = challenge(p, cut, list(src[-1]), extra, inside)
                samples[tuple((x[1], x[2], x[3][9], x[4][9]) for x in V)] += 1
            assert len(samples) == 1 and sum(samples.values()) == 144
            result.append([extra, inside, len(list(schedules())), V])
    return result
