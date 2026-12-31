"""Simultaneous operation and knot requests. Construct physical calendars."""

from collections import Counter
from functools import cache

from ..fiftyseven import nivenwalk as W
from ..fortyseven.common import past


@cache
def masks():
    return past(58, "lastbit")["masks"]


def kind(t):
    return (
        "U"
        if t % 6 in (1, 5)
        else "Q"
        if t % 6 == 3
        else "M"
        if t % 6 == 0
        else "A"
        if t % 12 in (2, 10)
        else "E"
    )


def knot(t):
    return [(v >> ((t - 1) % 30)) & 1 for v in masks()]


def costs(h, goal, z):
    s, r = h // 2, (h + 1) // 2
    y = max(0, 2 * z - h)
    if goal == "point":
        return r, r, s, 0, 0
    if goal == "action":
        return y, y, h - y, h, max(0, z + y - h + 1)
    assert goal == "both"
    return r, r, s, h, max(0, z - s + 1)


def total(mult, counts):
    a, b, c = (2, 3, 4) if not mult else (mult + 3, mult + 3, mult + 4)
    i, j, l, d, x = counts
    return i * a + j * b + (l + d) * c + (c - a) * x


def verify(h, goal, plan, z, explicit=False):
    K = 2 * h - z
    assert len(plan) == 6 * h - 3
    expected = costs(h, goal, z)
    A = Counter(plan)
    assert tuple(A[i] for i in W.ROWS) + (sum(v == 1 for v in plan[1::2]),) == expected
    assert A[-1] == K
    assert W.result(expected[:4], W.GOALS[goal], h - 1)
    knot_counts = [0] * 6
    receipts = []
    fees = [0, 0, 0]
    for t, b in enumerate(plan, 1):
        if b == -1:
            knot_counts = [x + y for x, y in zip(knot_counts, knot(t), strict=True)]
            if explicit:
                receipts.append([t, "K"])
        elif b:
            items = []
            for i, e in enumerate((0, 1, 7)):
                price, n = next((x, n) for r, x, n in W.step(t, e) if r == b)
                fees[i] += price
                items.append([price, n])
            if explicit:
                receipts.append([t, items[0][1], b, items[0][0]])
    assert min(knot_counts) >= h
    assert fees == [total(e, expected) for e in (0, 1, 7)]
    return [goal, expected, fees, knot_counts, receipts]


def build(h, goal, z):
    q = h - z
    i, j, l, d, x = costs(h, goal, z)
    umin = max(0, z - q)
    y = z - umin if goal != "action" else umin
    plan = [0] * (6 * h - 3)

    def buy(r, k, f):
        t = [t for t, v in enumerate(plan, 1) if not v and f(t)]
        assert 0 <= k <= len(t)
        for a in t[:k]:
            plan[a - 1] = r

    buy(1, x, lambda t: kind(t) == "A")
    buy(-1, q, lambda t: kind(t) in ("A", "E") and t % 5)
    buy(-1, q, lambda t: kind(t) == "M" and t % 5)
    buy(-1, y, lambda t: kind(t) == "Q" and t % 5)
    buy(-1, z - y, lambda t: kind(t) == "U" and t % 5)
    buy(1, i - x, lambda t: kind(t) == "U")
    buy(2, j, lambda t: kind(t) == "U")
    buy(3, l, lambda t: kind(t) == "Q")
    buy(7, d, lambda t: t % 2)
    return plan


def limits(h):
    s = h // 2
    return {"point": 2 * h // 3, "action": s, "both": max(1, s - 1)}


def run(times=None, inputs=None):
    laws = []
    for t in range(1, 61):
        a, b, c, d, _e, _f = knot(t)
        assert a + b + c + d <= 3 and a + b + c <= 2 + int(
            kind(t) == "Q" and t % 5 != 0
        )
        assert b + c <= 1 + int(t % 2 == 1 and t % 15 != 0)
        assert not b or t % 2 or kind(t) == "M"
        laws.append([t, kind(t), knot(t), W.step(t, 0)])
    out = []
    for h in range(2, 31):
        front = []
        for goal, z0 in limits(h).items():
            for z in range(z0, 2 * h // 3 + 1):
                p = build(h, goal, z)
                data = verify(
                    h, goal, p, z, explicit=h in (2, 3, 4, 5, 6, 9, 10, 12, 17)
                )
                front.append([2 * h - z, *data])
        out.append([h, front])
    return {"dates": laws, "schedules": out}
