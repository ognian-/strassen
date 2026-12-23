"""Held-generator confidence rule and grouped decisions on identical observed fees."""

from collections import Counter, defaultdict
from math import sqrt
from statistics import mean, stdev

from ..fortyfive.learning import packing
from .common import get, past


def admit(train, test, play, cap, tick):
    # Approximate paired lower confidence limit across full generators.
    savings = []
    for k in sorted({r[0] for r in train}):
        rows = [r for r in train if r[0] == k]
        x, y, *_ = play(rows, cap)
        savings.append(y - x)
    floor = mean(savings) - 1.96 * stdev(savings) / sqrt(len(savings))
    return [
        tick,
        len(savings),
        floor,
        cap,
        play(test, cap if floor > 0 else 0),
        play(test, cap),
    ]


def quotes():
    out = []
    for panel in [past(43, "quotes"), get("quotes")]:
        groups = defaultdict(list)
        for i, k, d, base, old, new, (v, a, b) in panel:
            groups[k, d].append([old, new, a, b])
        # Choose one shared exception pair. If it is not a recorded
        # attaining pair use the fixed baseline rather than infer a gain.
        trials = []
        for key, G in sorted(groups.items()):
            wins = Counter()
            for u, v, a, b in G:
                wins[a, b] += u - v
            best, action = max((v, k) for k, v in wins.items())
            trials.append([key, len(G), action, best, sum(u - v for u, v, a, b in G)])
        out.append(trials)
    return out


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
                        hist[k, t if extra else None][y] += 1
                bill = len(rows) * int(extra)
                skip = 0
                for _, k, t, y in rows:
                    g = hist[k, t if extra else None]
                    if not g or 2 * (g.total() - max(g.values())) >= price * g.total():
                        bill += price
                        skip += 1
                    else:
                        bill += 2 * (min(g, key=lambda x: (-g[x], x)) != y)
                return [bill, skip]

            out.append([root, price, len(rows), score(False), score(True)])
    return out


def run(times, inputs):
    return dict(quotes=quotes(), packing=packing(admit), angles=angles())
