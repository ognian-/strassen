"""Physical uninterrupted clocks versus all calendars with one skipped date."""

from functools import cache

import numpy as np

from .markdates import breaks
from .retune import set_up, solve
from .together import masks


@cache
def hole(h):
    full = breaks(h)[1]
    if full:
        return full[0]
    # Missing a date outside h cannot expose failure when the full test passes.
    for j in range(30):
        if not h >> j & 1:
            continue
        for r in range(30):
            z = (1 << r) - 1
            base = (z & h).bit_count()
            lower, upper = int(j >= r), 1000
            for m in masks():
                a = m.bit_count() - h.bit_count()
                b = base - (z & m).bit_count() + (m >> j & 1)
                if a > 0:
                    lower = max(lower, -(-b // a))
                elif a < 0:
                    upper = min(upper, b // a)
                elif b > 0:
                    upper = -1
            if lower <= upper:
                assert lower <= 31
                return lower * 30 + r
    return None


def first(h):
    return next(
        (d for d, k in ((2, 1), (3, 2), (5, 3)) if (h % (1 << d)).bit_count() < k), None
    )


@cache
def violation(a, h):
    if a == 0:
        return first(h)
    if a == 1:
        x = breaks(h)[1]
        return x[0] if x else None
    return hole(h)


def target(a):
    def compare(P, Q, L, R):
        H = (P[L] != Q[R]) @ (1 << np.arange(30))
        bad = H >= 0
        for m in masks():
            bad &= (H & m) != m
        for i in np.flatnonzero(bad):
            h = int(H[i])
            k = violation(a, h)
            if k is not None:
                return int(i), [z for z in range(min(k, 30)) if not h >> z & 1]

    return compare


def run(times, inputs):
    X, L, R = set_up()
    replay = []
    for low in range(2):
        before = [8 * low] * 3
        for obj in range(3):
            start = 8 * low
            for j, k in enumerate((9, 2, 1)):
                row = solve(X, L, R, low, k, max(start, before[j]), target(obj))
                start = before[j] = row["cost"]
                replay.append([obj, row])
    return replay
