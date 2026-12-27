"""Count all contingent minimax checkpoint plans on two real time scales."""

from collections import Counter
from itertools import accumulate
from math import prod

import numpy as np

from ..fiftyfour._pages import step, workload
from ..fortyseven.common import get
from .primestops import STOP, WIDTHS, adapt, tape, work

REQUIRES = ("primestops",)


def minima(P, h):
    D = np.asarray(P[:h], dtype=np.int64)
    assert h >= 2 and (D[1:] > D[:-1]).all()
    # Candidate rows are first checkpoint k. Columns are first failure i.
    idx = np.arange(h)
    first = idx[:-1]
    prior = np.where(idx[:, None] <= first, D[:, None], D[0])
    R = D[:-1] - prior
    # In a branch after failure i, purchase replacement t>=i. The
    # adversary chooses the last date before t or the last date overall.
    # B is the optimal *second* price as a function of (i,current base).
    fees = np.empty_like(R)
    for i in first:
        a = np.where(idx[i:] > i + 1, D[idx[i:] - 1], D[0])[None, :]
        b = D[-1] - D[i:]
        fees[:, i] = np.maximum(a - prior[:, i, None], b).min(1)
    Q = (R + fees).max(1)
    keys = np.flatnonzero(Q == Q.min())
    best = int(Q.min())
    counts = []
    for k in keys:
        room = best - R[k]
        ways = []
        for i in first:
            # Search the interval between a decreasing and an increasing bound.
            lo = max(i, int(np.searchsorted(D, D[-1] - room[i])))
            hi = max(
                i + 1, int(np.searchsorted(D, prior[k, i] + room[i], side="right"))
            )
            ways.append(int(min(h - 1, hi) - lo + 1))
        assert min(ways) >= 1
        counts.append([int(k), prod(ways), ways.count(1), ways])
    return best, counts


def describe(rows, h):
    total = changes = flags = erosion = weak = 0
    early = Counter()
    strong = Counter()
    sample = None
    for j, P in enumerate(rows):
        value, ties = minima(P, h)
        total += value
        a = ties[0]
        b = min(ties, key=lambda x: (-x[1], x[0]))
        early[a[0]] += 1
        strong[b[0]] += 1
        changes += a[0] != b[0]
        flags += len(ties) > 1
        erosion += a[2] - b[2]
        weak += min(z[2] for z in ties) < b[2]
        if sample is None and a[0] != b[0]:
            sample = [j, list(P[:h]), value, ties]
            assert all(adapt(P, h, k) == value for k, *_ in ties)
    return [
        h,
        len(rows),
        total,
        flags,
        changes,
        erosion,
        weak,
        sorted(early.items()),
        sorted(strong.items()),
        sample,
    ]


def incoming():
    choices = []
    W = Counter()
    for start in range(1, 4097):
        x = start
        charges = []
        n = v = 0
        for i in range(14):
            b = x & 1
            if b:
                v = 3 * v + (1 << i)
                n += 1
            x = step(x)
            W[i + 1, n, v % 3**n] += 1
            charges.append(1 + b)
        choices.append(charges)
    assert W == workload()
    result = []
    for h in range(2, 15):
        seq = [list(accumulate(reversed(row[:h]), initial=0)) for row in choices]
        # Consecutive starts give a full parity period up to h=12.
        count = len({tuple(t) for t in seq})
        assert count == min(1 << h, 4096)
        result.append([describe(seq, h), describe([list(range(h + 1))], h)])
    return result


def run(times, inputs):
    z = get("primestops", inputs)
    _, R, W, _ = tape.replay(STOP)
    P = work(R, W)["tests"]
    starts = list(range(0, STOP, 128))
    old = [P[i : i + 129] for i in starts[:64]]
    late = [P[i : i + 129] for i in starts[64:]]
    first = [describe(old, h) for h in WIDTHS]
    second = [describe(late, h) for h in WIDTHS]
    for a, b in zip(second, z["replay"], strict=True):
        assert a[2] <= b["rewrite"] == sum(adapt(v, b["h"], b["cut"]) for v in late)
    assert z["caps"] == list(map(max, zip(*R, strict=True)))
    return {"program": [first, second], "incoming": incoming()}
