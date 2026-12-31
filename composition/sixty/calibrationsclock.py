"""Directed total silent lengths on the full LVIII box and all three caps."""

import argparse
import json
from functools import cache
from pathlib import Path

from gmpy2 import mpq as Q

from ..fiftynine.cohort import slab
from ..fiftyseven.calibrations_clock import quote, t, window
from ..fortyseven.common import past

WIDTH = 10**42
MESH = 1 << 41


@cache
def coefficients():
    def poly(a):
        l, c, r = (t.adverse(None, a, i * t.EPS) for i in (-1, 0, 1))
        return [
            c,
            tuple(Q(x - y, 2) for x, y in zip(r, l, strict=True)),
            tuple(Q(x + y, 2) - z for x, y, z in zip(r, l, c, strict=True)),
        ]

    zero, one = poly(0), poly(1)
    g = [
        tuple(x - y for x, y in zip(u, v, strict=True))
        for u, v in zip(one, zero, strict=True)
    ]
    f = [tuple(-x for x in u) for u in zero]
    # The 8,10 comparison is independent of the separation allowance.
    u, v = (t.adverse(None, a, 0, t.EPS) for a in (0, 1))
    C = f + g + [tuple(-x for x in u), tuple(x - y for x, y in zip(v, u, strict=True))]
    scale = Q(2**256) / max(abs(x) for r in C for x in r)
    return tuple(tuple(int(x * scale // 1) for x in r) for r in C)


def bounds(u, v, r):
    assert u > 0 and v > 0
    l = u * WIDTH // (v + r)
    h = (u + r) * WIDTH // v + 1
    assert h - l <= 2
    return l, h


def evaluate(q):
    m, n = map(int, q.as_integer_ratio())
    R = n * n + m * n + m * m
    a, b, c, d, e, f, g, h = (
        (x * n + y * m) * n + z * m * m for x, y, z in coefficients()
    )
    return (a, b, c, d, e, f, R), bounds(g, h, R)


def value(row, i):
    a, b, c, d, e, f, R = row
    return bounds(
        (a * MESH + b * i) * MESH + c * i * i,
        (d * MESH + e * i) * MESH + f * i * i,
        R * (MESH * MESH + MESH * i + i * i),
    )


def lt(x, y):
    if x[1] < y[0]:
        return True
    assert x[0] > y[1], (x, y)
    return False


def first(lo, hi, yes):
    # Largest false, least true at the declared dyadic resolution.
    while hi - lo > 1:
        m = (lo + hi) // 2
        if yes(m):
            hi = m
        else:
            lo = m
    return [lo, hi]


def panel(b, old, held):
    n = old["cap"]
    q, high = quote(b, n, t.R8, 0)

    def bound(x):
        a = int(x * WIDTH)
        assert Q(a, WIDTH) == x
        return a, a

    left, end = bound(t.R8), bound(b["R8"])
    rows = []
    for _ in range(old["plateaus"]):
        slope, ten = evaluate(q)
        e = value(slope, 0)
        assert lt(left, e) and lt(ten, e) and lt(value(slope, MESH), ten)
        assert not lt(end, left)
        assert (
            high.numerator * q.denominator - q.numerator * high.denominator == 1
            and high.denominator + q.denominator > n
        )
        top = ten if lt(ten, end) else end
        if lt(left, top):
            rows.append((slope, left, top, str(q), top == end))
        left = e
        high, q = q, t.prev(q, n)
    assert lt(end, left)
    assert len(rows) == held["counts"][0]

    def length(i):
        low = up = count = closed = 0
        for slope, l, u, _, clip in rows:
            v = value(slope, i)
            if lt(l, v):
                r = v if lt(v, u) else u
                closed += int(clip and r == u)
                low += r[0] - l[1]
                up += r[1] - l[0]
                count += 1
        return [count, low, up, closed]

    readings = [length(MESH * i // 4) for i in range(5)]
    assert [r[0] for r in readings] == held["counts"]
    for i, k in zip((-1, 0), old["lower measure"], strict=True):
        assert (
            k * 10**19 <= readings[i][1]
            and readings[i][2] < (k + readings[i][0]) * 10**19
        )

    def halfway(i):
        _, lo, hi, _ = length(i)
        if 2 * hi < readings[0][1] + readings[-1][1]:
            return True
        assert 2 * lo > readings[0][2] + readings[-1][2]
        return False

    def when(k):
        left, right = 0, MESH
        witness = None
        last = 0
        lastq = None
        for row in rows:
            s, v, q = row[0], row[k], row[3]
            if lt(value(s, right), v):
                left, right = first(0, right, lambda i, s=s, v=v: lt(value(s, i), v))
                witness = q
            if lt(v, value(s, last)) and lt(value(s, MESH), v):
                last, _ = first(last, MESH, lambda i, s=s, v=v: lt(value(s, i), v))
                lastq = q
        assert witness and lastq
        return [[left, right, witness], [last, last + 1, lastq]]

    # Verify both late pairs on the first and last shared quotes at each cap.
    for q in (Q(rows[0][3]), Q(rows[-1][3])):
        for a in (t.R8, b["R8"]):
            for r in (t.R12, b["R12"]):
                b["far"](q, a, r, 12, 12)
    return {
        "cap": n,
        "slab": old["plateaus"],
        "size": len(rows),
        "duration": readings,
        "length_changes": when(2),
        "count_changes": when(1),
        "half": first(0, MESH, halfway),
        "closed": [q for *_, q, c in rows if c],
    }


def run():
    b = window()
    slab(b)
    old = past(58, "calibrations_jointclock")
    held = past(59, "cohort")
    assert old["lost"] == held["lost"] and len(held["lost"]) == 7
    return {
        "scale": WIDTH,
        "mesh": MESH,
        "panels": [
            panel(b, x, y) for x, y in zip(old["joint"], held["signed"], strict=True)
        ],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
