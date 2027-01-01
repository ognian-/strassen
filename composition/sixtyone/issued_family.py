"""Two cells for the lifted terminal-forcing family. All checked table entries are rational."""

import argparse
import json
from functools import cache
from math import log
from pathlib import Path

U = 10**9
# s endpoints in thousandths, a threshold in millionths and d,p,q in millionths.
BANDS = [
    (0, 15, 1013500, 10000, 450000, 200000),
    (15, 30, 1015500, 7200, 454000, 230000),
    (30, 50, 1017000, 5300, 460000, 250000),
    (50, 90, 1019000, 3650, 468000, 285000),
    (90, 160, 1022000, 2600, 480000, 350000),
    (160, 1000, 1025000, 0, 500000, 400000),
]
Q = 1 << 72
PRICE = 2450600000
SAFETY = 10**18  # units Q*U; >10^5 times the accumulated log error


def close_log(a, b):
    # 1<=a/b<=2. Atanh remainder <2^(-72), 28 terms.
    assert b <= a <= 2 * b
    r = Q * (a - b) // (a + b)
    square = r * r // Q
    t = r
    v = 0
    for i in range(1, 56, 2):
        v += t // i
        t = t * square // Q
    return 2 * v


LN2 = close_log(2, 1)


@cache
def ln(a):
    assert 0 < a <= 8 * U
    x, y = a, U
    k = 0
    while x < y:
        x *= 2
        k -= 1
    while x > 2 * y:
        y *= 2
        k += 1
    return close_log(x, y) + k * LN2


@cache
def term(a):
    return a * ln(a) if a else 0


def h(a, b):
    return term(a + b) - term(a) - term(b)


def ff(a, b):
    return (a + b) * log(a + b) - (a * log(a) if a else 0) - (b * log(b) if b else 0)


def ceil(a, b):
    return (a + b - 1) // b


def rectangle(s, end, p, q, d, left, right):
    x = U - s - d
    z = 4 * U + s - p - q
    cap = h(x, d) - h(U - end - d, d)
    assert 2 * x >= U and z > 2 * U and U // 2 + s < U
    early = (
        h(7 * U - z - x, z + x)
        - h(p, U - p)
        - h(q, 2 * U - q)
        - h(x, d)
        + h(right, q)
        + cap
        - 7 * U * ln(PRICE)
    )
    terminal = h(U + s, U - s) - 2 * U * LN2 + cap + h(left, 2 * U - left) - 2 * U * LN2
    table = []

    def e(v, y):
        return early + h(z - y, x + y) - h(y, v - y)

    def l(v, y):
        return terminal + h(v, U + s - v) - h(x, y)

    # On a saturated segment late is maximized at v=s+d/2.
    t = s + d // 2
    assert d % 2 == 0 and (not d or l(t, t) < -SAFETY), (
        "forced",
        s,
        end,
        p,
        q,
        d,
        left,
        right,
        t,
        l(t, t) / (Q * U),
    )

    def shot(v, pay):
        target = (
            terminal / (Q * U) + ff(v / U, 1 + s / U - v / U) + pay / (Q * U) + 1e-8
        )
        lo, hi = 0, v
        while hi - lo > 1:
            y = (lo + hi) // 2
            if ff(x / U, y / U) > target:
                hi = y
            else:
                lo = y
        return max(hi, v * x // (z + x - v))

    def cut(a, b):
        if z - b > x + b and e(b, b) < -SAFETY:
            table.append([b, a, b])
            return
        if a:
            penalty = ceil(Q * (b - a) ** 2 * (a + U + s - b), 8 * a * (U + s - b))
            y0 = shot(a, penalty)
            y1 = shot(b, penalty)
            assert 0 <= y0 <= a and 0 <= y1 <= b
            if (
                max(e(a, y0), e(b, y1)) + ceil(Q * (y0 - y1) ** 2, 2 * U) < -SAFETY
                and max(l(a, y0), l(b, y1)) + penalty < -SAFETY
            ):
                table.append([b, y0, y1])
                return
        assert b - a >= 100, (s, end, p, q, d, left, right, a, b, e(a, a) / (Q * U))
        c = (a + b) // 2
        cut(a, c)
        cut(c, b)

    cut(0, s + U // 2)
    return table


def run():
    data = []
    for sa, sb, c, d, p, q in BANDS:
        s = sa * 10**6
        end = sb * 10**6
        d, p, q, c = [t * 1000 for t in (d, p, q, c)]
        a = [rectangle(s, end, 545320000, 635960000, 0, U, c)]
        l = c
        while l < 2 * U:
            step = (
                10**7
                if l < 1130000000
                else (
                    25 * 10**6
                    if l < 1250000000
                    else (10**8 if l < 1600000000 else 4 * 10**8)
                )
            )
            r = min(2 * U, l + step)
            a.append([l, r, rectangle(s, end, p, q, d, l, r)])
            l = r
        data.append(a)
    return {"unit": U, "bands": BANDS, "cells": data}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
