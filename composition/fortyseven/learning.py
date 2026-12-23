"""Held-generator confidence rule and grouped decisions on identical observed fees."""

from collections import Counter, defaultdict
from math import sqrt
from statistics import mean, stdev

from ..fortyfive.learning import packing
from .common import past


def admit(train, test, play, cap, tick):
    val = [r for r in test if r[0] < 1000]
    test = [r for r in test if r[0] >= 1000]
    savings = []
    for k in sorted({r[0] for r in train}):
        rows = [r for r in train if r[0] == k]
        x, y, *_ = play(rows, cap)
        savings.append(y - x)
    floor = mean(savings) - 1.96 * stdev(savings) / sqrt(len(savings))
    gains = []
    for k in sorted({r[0] for r in val}):
        x, y, *_ = play([r for r in val if r[0] == k], cap)
        gains.append(y - x)
    return [
        tick,
        cap,
        floor,
        min(gains),
        sum(gains),
        play(test, cap if floor > 0 and min(gains) > 0 else 0),
        play(test, cap),
    ]


def angles():
    data = []
    for tag, rows in past(40, "angles"):
        by = defaultdict(int)
        for (pos, i, L, R, p, q, u, v, x, y, a, b), n in rows:
            by[pos, i, tuple(L), tuple(R), p, q] += (a - b) * n
        for (pos, i, l, r, p, q), s in by.items():
            t = l[-1]
            # cos(theta)>=1/sqrt(2) between two binary clade vectors.
            sector = 2 * (p & q).bit_count() ** 2 >= p.bit_count() * q.bit_count()
            key = tuple(tuple((v & t).bit_count() for v in g[1:3]) for g in (l, r))
            data.append([pos, key, sector, (s > 0) - (s < 0)])
    out = []
    for root in sorted({t[0] for t in data}):
        for price in (1, 2):
            rows = [r for r in data if r[0] == root]

            def score(extra):
                hist = defaultdict(Counter)
                for pos, k, t, y in data:
                    if pos != root:
                        hist[k, None][y] += 1
                        hist[k, t][y] += 1

                def action(g):
                    if not g or 2 * (g.total() - max(g.values())) >= price * g.total():
                        return None
                    return min(g, key=lambda x: (-g[x], x))

                reads = changes = bill = 0
                for _, k, t, y in rows:
                    a = action(hist[k, None])
                    b = a
                    if extra and len(hist[k, None]) > 1:
                        reads += 1
                        b = action(hist[k, t])
                        changes += int(a != b)
                    bill += price if b is None else 2 * (b != y)
                return [bill + reads, reads, changes]

            out.append([root, price, len(rows), score(False), score(True)])
    return out


def run(times, inputs):
    return dict(packing=packing(admit, 700), angles=angles())
