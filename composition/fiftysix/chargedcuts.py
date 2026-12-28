"""One lost replacement and the price of addressing the entire tied response."""

from math import prod

import numpy as np

from ..fiftyfive.countstops import minima
from ..fiftyfive.primestops import STOP, WIDTHS, tape, work
from ..fortyseven.common import past


def schedules(prefix, h):
    V, ties = minima(prefix, h)
    D = np.array(prefix[:h], dtype=np.int64)
    first = np.arange(h - 1)
    A = np.where(np.arange(h)[:, None] <= first, D[:, None], D[0])
    R = D[:-1] - A
    second = np.empty_like(R)
    for i in first:
        idx = np.arange(i, h)
        c = np.where(idx > i + 1, D[idx - 1], D[0])
        bills = np.maximum(D[-1] - D[idx], c[None, :] - A[:, i, None])
        second[:, i] = np.partition(bills, 1, axis=1)[:, 1]
    guaranteed = (R + second).max(1)
    options = []
    bits = (h - 1).bit_length()
    for k, n, b, W in ties:
        forced = R[k] + second[k] > V
        assert np.array_equal(forced, np.array(W) == 1)
        options.append([k, n, b, bits + (n - 1).bit_length(), int(guaranteed[k])])
    x = min(options)
    y = min(options, key=lambda s: (-s[1], s[0]))
    z = min(options, key=lambda s: (s[3], s[0]))
    q = int(guaranteed.min())
    # At the robust cap, any two acceptable dates in each branch form
    # an ordered fallback. Knowing which date went missing determines
    # whether to use the first or the second.
    remedies = []
    for k in np.flatnonzero(guaranteed == q):
        room = q - R[k]
        amount = []
        for i in first:
            lo = max(i, int(np.searchsorted(D, D[-1] - room[i])))
            hi = max(i + 1, int(np.searchsorted(D, A[k, i] + room[i], side="right")))
            amount.append(int(min(h - 1, hi) - lo + 1))
        assert min(amount) >= 2
        n = prod(a * (a - 1) for a in amount)
        remedies.append([int(k), n, bits + (n - 1).bit_length()])
    top = min(remedies, key=lambda s: (-s[1], s[0]))
    return [V, q, x, y, z, options, top]


def describe(P, h):
    rows = [schedules(v, h) for v in P]
    delta = [sum(r[i] for r in rows) for i in (0, 1)]
    summaries = []
    for i in (2, 3, 4):
        summaries.append([sum(r[i][j] for r in rows) for j in (2, 3, 4)])
    samples = []
    tests = [
        lambda s: s[3][-1] > s[2][-1],
        lambda s: s[3][-1] < s[2][-1],
        lambda s: s[3][0] != s[4][0],
        lambda s: s[6][0] not in {v[0] for v in s[5]},
    ]
    for f in tests:
        ids = [j for j, s in enumerate(rows) if f(s)]
        samples.append(
            [len(ids), [ids[0], P[ids[0]][:h], rows[ids[0]]] if ids else None]
        )
    return [h, delta, summaries, samples, sum(r[6][2] for r in rows)]


def run(times, inputs):
    _, R, W, _ = tape.replay(STOP)
    P = work(R, W)["tests"]
    starts = list(range(0, STOP, 128))
    old = past(55, "countstops")["program"]
    sections = []
    for group, prior in zip((starts[:64], starts[64:]), old, strict=True):
        rows = [P[i : i + 129] for i in group]
        report = []
        for h, z in zip(WIDTHS, prior, strict=True):
            r = describe(rows, h)
            assert r[1][0] == z[2] and r[2][0][0] - r[2][1][0] == z[5]
            report.append(r)
        sections.append(report)
    return sections
