"""Price a translated observation from either prior signed output."""

from collections import Counter

from ._write import emit

R = 15660


def arcs(c):
    return [
        ((2 * r - 1) ** 2 + i * r + c, r) for r in range(R - 5, R + 6) for i in range(8)
    ]


def cell(a, r, j):
    lo = a + (j - a) % 30
    hi = a + r - 1 - (a + r - 1 - j) % 30
    return lo, hi, 1 + (hi - lo) // 30


def mask_check():
    k = R // 180
    m = 6 * k
    H = [
        {3 * k - 1: (1, 1), 4 * k - 1: (-1, 0), m - 1: (0, -1)},
        {2 * k - 1: (-1, -1), 3 * k - 1: (1, 0), m - 1: (0, 1)},
    ]
    for v in H:
        w = set(v) | {m - 1 - j for j in v}
        assert len(w) == 6 and all(j + 2 not in w for j in w)
        assert all(j + 2 < m and j >= 2 for j in w if j not in {0, m - 1})
        assert len(w) * 2 * 2 + 4 < m // 2
    # Complete three reflected pairs on the first half, first one off all masks.
    cols = []
    for i in (3, 4 * k - 1, 3 * k - 1):
        a, b = H[0].get(i, (0, 0))
        assert m - 1 - i not in H[0]
        cols.append([2 * i + 1 - m, a, b])
    det = cols[0][0] * (cols[1][1] * cols[2][2] - cols[2][1] * cols[1][2])
    assert det
    return cols


def run():
    tally = Counter()
    mid = [set(), set()]
    ends = [set(), set()]
    seam = set()
    for (a, r), (b, t) in zip(arcs(1), arcs(2), strict=True):
        assert r == t and b == a + 1
        seam.update([a, a + r])
        for j in range(30):
            p = cell(a, r, j)
            q = cell(b, r, j)
            tag = "same" if p == q else "moved"
            for i, (l, h, n) in enumerate((p, q)):
                ends[i].update([l, h])
                if n % 2:
                    mid[i].add((l + h) // 2)
            assert p[2] >= 521 and q[2] >= 521
            if tag == "moved":
                assert (q[0] - p[0], q[1] - p[1]) in [(30, 0), (0, 30), (30, 30)]
                assert q[0] - p[0] + q[1] - p[1] == (60 if r == R else 30)
            tally.update({tag: 1, tag + "_pairs": p[2] // 2, tag + "_mids": p[2] % 2})
            if r == R:
                assert tag == ("same" if j != (a % 30) else "moved")
    assert len(seam) == 89 and ends[0] ^ ends[1] and len(ends[0] | ends[1]) == 5369
    assert len(mid[0] & mid[1]) == tally["same_mids"]
    common = tally["same_pairs"] - tally["same"] - 8
    one = common + tally["moved_pairs"] - tally["moved"]
    base = tally["moved_pairs"] + tally["moved_mids"] + tally["moved"] + 1
    return {
        "cells": tally,
        "pair_code": mask_check(),
        "signed_rank": [one, common, 2 * one - common],
        "nonmidpoint": [88 * R - len(mid[0]), 88 * R + 1 - len(mid[0] & mid[1])],
        "endpoint": [len(ends[0]), len(ends[0] | ends[1])],
        "all_fits": [2 * 2640 + 8, 2 * 2640 + len(seam) + 16],
        "extra_linear": one - common,
        "extra_point": [base + 24, base + 8],
    }


if __name__ == "__main__":
    emit(run)
