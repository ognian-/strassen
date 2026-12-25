"""Every labelled minimal equality and inequality specification through eleven names."""

from collections import Counter, defaultdict
from math import factorial

from ._anchors import catalogue, factors, multiply
from .common import old


def run(times, inputs):
    hist = Counter()
    shapes = Counter()
    lost = Counter()
    active = Counter()
    compact = defaultdict(list)
    top = {}
    for row in catalogue(inputs):
        n, p, m, a, d, _op, _f, H, s, Z = row
        count = factorial(p) * factorial(n - p) // a
        assert count * a == factorial(p) * factorial(n - p)
        active[n, p, d] += count
        if n <= 8:
            compact[n, p].append(row[2:])
        if (n, p) not in top or d > top[n, p][0]:
            top[n, p] = [d, []]
        if d == top[n, p][0]:
            top[n, p][1].append([m, a, count, H, s])
        hist[n, p, d, 0] += count
        shapes[n, p, d, ()] += count
        if n == 11:
            continue
        S = list(factors(row))
        T = tuple(sorted(S[:p]) + sorted(S[p:]))
        T0 = tuple((a, b, ()) for a, b, c in T)
        for N in range(n + 1, 12):
            for mask, total in multiply(T, N - n, p).items():
                q, r = divmod(factorial(p) * total, a)
                assert not r
                e = sum(mask)
                hist[N, p, d + e, e] += q
                shapes[N, p, d + e, mask] += q
            if Z:
                err = sum(multiply(T0, N - n, p).values()) - sum(
                    multiply(T, N - n, p).values()
                )
                w, r = divmod(factorial(p) * err, a)
                assert not r and w >= 0
                lost[N, p, n, d] += w
    repeat = {
        (h, e): count
        for t, h, e, m, count, z in old("quotients")["census"]
        if t == 4 and m
    }
    assert {
        (h, e): count for (n, p, h, e), count in hist.items() if n == 6 and p == 2
    } == repeat
    summary = []
    for n, p in sorted(top):
        winners = {}
        for (r, k, z, mask), q in shapes.items():
            if (n, p) != (r, k):
                continue
            e = sum(mask)
            if e not in winners or z > winners[e][0]:
                winners[e] = [z, 0, []]
            if z == winners[e][0]:
                winners[e][1] += q
                winners[e][2].append([mask, q])
        summary.append([n, p, sorted(winners.items())])
    return {
        "by_equalities": summary,
        "census": sorted(hist.items()),
        "excess": sorted(lost.items()),
        "compact": sorted(compact.items()),
        "active": sorted(active.items()),
        "top": sorted(top.items()),
    }
