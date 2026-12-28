"""One hidden shift or bank identity for several installations."""

import itertools
import json
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from math import floor
from pathlib import Path

from ..fiftyfive.onecomparison import grid


def thresholds(r, l, u):
    points = {Q(l), Q(u)}
    for v in range(-1, floor(r) + 3):
        points.update(Q(x) for x in (v - r, r - v) if l < x < u)
    P = sorted(points)
    return sorted(points | {(a + b) / 2 for a, b in itertools.pairwise(P)})


def regime(n, r, l, u, joint):
    z = grid(n, floor(r + l), floor(r - u))
    if z is None:
        return None
    q, p = z
    a, b = q, p if joint else (2 if p > 1 else 1)
    return (a, b, (a - 1).bit_length() + (b - 1).bit_length())


def pay(n, r, l, u, joint, h, D=1):
    values = thresholds(r, l, u)

    @cache
    def search(i, j):
        z = regime(n, r, values[i], values[j], joint)
        choices = []
        if z:
            choices.append((h * z[2], 0, [[str(values[i]), str(values[j]), *z]]))
        for t in range(i, j):
            x = search(i, t)
            y = search(t + 1, j)
            choices.append((D + max(x[0], y[0]), 1 + max(x[1], y[1]), x[2] + y[2]))
        return min(choices)

    answer = search(0, len(values) - 1)
    search.cache_clear()
    return answer


def shifted():
    rows = []
    for k in range(45):
        r = Q(k, 4)
        l, u = -Q(1, 4), Q(1, 4)
        for joint in [False, True]:
            raw = regime(11, r, l, u, joint)
            split = regime(11, r, 0, u, joint)
            assert split == regime(11, r, l, 0, joint)
            prices = []
            for h in [1, 2, 7]:
                V = pay(11, r, l, u, joint, h)
                assert V[0] == min([1 + h * split[2]] + ([h * raw[2]] if raw else []))
                prices.append(V[0])
            rows.append([k, joint, raw, split, prices])
    return rows


def front(rows):
    out = []
    for x, y in sorted(rows):
        if not out or y < out[-1][1]:
            out.append([x, y])
    return out


def event(early, late, m):
    # After dividing sums by m^(h-1), early adds 2m. Delay costs
    # nothing but imposes a shared first question.
    def fold(h):
        shifted = [[h * a + 1, h * b + 2 * m] for a, b in early]
        delayed = [[h * a, h * b] for a, b in late]
        combined = front(shifted + delayed)
        return (
            combined != delayed,
            combined[0][0] < delayed[0][0],
            combined[-1][1] < delayed[-1][1],
            combined,
        )

    limit = max(2, 2 * m + 1)
    # Strictly new price, peak or total can first appear only when
    # h*delta >= fee at one of the two integer fees.
    times = []
    for i in range(3):
        if not fold(limit)[i]:
            times.append(0)
            continue
        lo, hi = 0, limit
        while hi - lo > 1:
            t = (lo + hi) // 2
            if fold(t)[i]:
                hi = t
            else:
                lo = t
        times.append(hi)
    return times, fold


def banks():
    root = Path(__file__).resolve().parents[2] / "artifacts"
    data = json.loads((root / "campaign55/latebank.json").read_text())["fronts"]
    old = json.loads((root / "campaign53/overlaps.json").read_text())["cases"]
    stats = Counter()
    sample = []
    for k, u, v, stop, d, pad, _, early, late in data:
        z = (old[k][0] | 32).bit_count()
        m = z * (2 * (d + pad) + 1)
        times, fold = event(early, late, m)
        assert bool(times[0]) == (early != late)
        stats[stop, d, pad, *times] += 1
        if k == 80 and stop and d == 5 and pad and (u, v) == (3, 6):
            sample = [
                k,
                u,
                v,
                z,
                m,
                early,
                late,
                times,
                [[h, fold(h)[3]] for h in range(1, 13)],
            ]
    assert sample
    return {
        "first": [[*row, value] for row, value in sorted(stats.items())],
        "sample": sample,
    }


def run(times, inputs):
    # Asymmetric displacement allowing simultaneous access to three
    # different width regions. Both instantaneous and delayed controls.
    signs = shifted()
    other = []
    for k in range(9):
        for joint in [False, True]:
            V = pay(11, Q(k, 4), Q(-1), Q(1), joint, 4)
            other.append([k, joint, *V])
    return {"sign": signs, "full": other, "bank": banks()}
