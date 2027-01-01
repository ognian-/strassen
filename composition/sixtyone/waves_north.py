"""Shorter all-gap seam commitments with literal north lifts."""

import argparse
import json
from fractions import Fraction as Q
from pathlib import Path

from composition.sixty.north_gaps import choose, letters, lift, step, windows


def age(w, b):
    m, T = 0, 0
    while True:
        if m - T >= b + 14 and (w * (1 << (m - b)) >= 1152):
            assert 6**T <= 2**m < 6 ** (T + 1)
            return m
        m += 1
        T += int(6 ** (T + 1) <= 2**m)


def gap(b, p):
    q = 11
    beta = Q(2, 3)
    scale = beta**q
    w = 2 * scale
    k = age(w, b)
    B = w * beta**k
    j = age(B, b)
    h = Q(1, 4 << b)
    R, suffix = choose(
        1, k, *[scale * (2 + h * (p + u)) * 4 / 9 for u in (Q(3, 4), Q(7, 8))], w
    )
    P = R / scale
    l, prefix = choose(
        -1,
        j,
        *[1 - B / 2 * (P + (2 - h * (p + u)) * 4 / 9) for u in (Q(1, 4), Q(3, 8))],
        B,
    )
    N = 2 * (1 - l) / B - P
    U = Q(9, 4) * P - 2
    V = 2 - Q(9, 4) * N
    assert p * h < V < U < (p + 1) * h
    n = 2 + j + k + q
    seq = prefix + suffix + (0,) * q
    word = letters((*seq, 2))
    assert len(word) == n and word == letters((*seq, -2))
    A = ((-1, 1),)
    for i in range(n - 1):
        A = step(word[i], A, 1 << i, word[i + 1])
    assert len(A) == 2 and windows(0, A, 1 << (n - 1), 0, 4 << b) == [
        (-(1 << b), p),
        (p + 1, 1 << b),
    ]
    starts = [
        lift((*seq, -2, 0), (p * h + U) / 2 - 1, Q(-1, 4), p * h),
        lift((*seq, 2, 0), ((p + 1) * h + V) / 2 + 1, (p + 1) * h, Q(1, 4)),
    ]
    return [
        p,
        l.numerator,
        R.numerator,
        max(x.bit_length() for row in starts for x in row),
    ], [j, k, q, n]


def run():
    data = []
    for b in (*range(6), 16, 32, 64):
        pairs = range(-(1 << b), 1 << b) if b <= 5 else (-(1 << b), -1, 0, (1 << b) - 1)
        rows = []
        for p in pairs:
            row, lengths = gap(b, p)
            rows.append(row)
        data.append(
            {
                "b": b,
                "j k q past": lengths,
                "gaps [p,left,right,max encoded bits]": rows,
            }
        )
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
