"""Digit classification of every exceptional ceiling on the physical strip."""

import argparse
import json
from fractions import Fraction
from math import comb
from pathlib import Path

from .north_drop import boundary, capacity, difference, marker

SHORT = (1, 2, 3, 4)
LONG = (6, 7, 8, 9, 14, 19, 24)


def normalize(k):
    a = 0
    while k % 5 == 0:
        k //= 5
        a += 1
    return k, a


def obstruction(m, r):
    return (m in SHORT and r != 0) or (m in LONG and r == 2)


def exceptional(k, t):
    m, a = normalize(k)
    r = boundary(k) % 3
    if t == 1:
        return a >= 2 and m == 1 and r == 1
    if t or a == 0:
        return False
    if a == 1:
        return m in (4, 9, 24)
    return obstruction(m, r)


def degree(p):
    k = capacity(p - 1)
    return 5 * k - 1 - exceptional(k, p - 1 - boundary(k))


def digit(m):
    return (
        sum(
            comb(m + h - 1, h) * comb(2 * j, j)
            for h in range((m - 1) // 4 + 1)
            for j in (m - 1 - 4 * h,)
        )
        % 5
    )


def mod25(e, j):
    b = Fraction(1)
    for k in range(j):
        b *= (e - k) / (k + 1)
    return b.numerator * pow(b.denominator, -1, 25) % 25


def run():
    period = []
    for m in SHORT + LONG:
        row = []
        for a in range(2, 8):
            k = m * 5**a
            row.extend((a, t) for t in (0, 1) if exceptional(k, t))
            assert all(exceptional(k, t) == exceptional(k * 5**6, t) for t in (0, 1))
        period.append([m, row])
    assert sum(len(v) for m, v in period) == 32
    z = [mod25(Fraction(3, 2), j) for j in (24, 4)] + [comb(29, 5) % 25]
    assert (z[0] + z[1] * z[2]) % 25 == 0
    small = []
    lost = []
    charged = 0
    for p in range(1, 1025):
        k = capacity(p - 1)
        m, a = normalize(k)
        t = p - 1 - boundary(k)
        r = boundary(k) % 3
        fail = marker(k, p - 1) > 3 * ((p - 1) // 3)
        assert fail == (
            (t == 0 and obstruction(m, r)) or (t == 1 and m == 1 and r == 1)
        )
        if fail:
            charged += 1
            if p <= 153:
                top = [difference(u, p) for u in (1, 3)]
                small.append([p, k, m, a, t, r, digit(m), top])
                assert (not any(top)) == exceptional(k, t)
            if t == 0 and a == 1:
                assert exceptional(k, t) == (digit(m) == 0)
        if exceptional(k, t):
            assert fail
            lost.append([p, k, m, a, t, degree(p)])
    return {
        "period": period,
        "mod25": z,
        "lost": lost,
        "actual": small,
        "charged": charged,
    }


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    file = cmd.parse_args().out
    file.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
