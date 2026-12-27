"""Minimum adaptive partition tests with support at most two edges and zero or one lie."""

from collections import Counter
from functools import cache

from ._section import board


def weight(a, b, t):
    return (t + 1) * a.bit_count() + b.bit_count()


def solve(exact, e):
    pats, yes = board(exact)
    depth = 7 + e * (3 if exact else 4)
    full = (1 << len(pats)) - 1
    win = {}

    @cache
    def go(a, b, t):
        assert not a & b
        if (a | b).bit_count() <= 1:
            return True
        if weight(a, b, t) > 1 << t:
            return False
        options = {}
        for k, y in yes.items():
            v, w = sorted([(a & y, (a & ~y) | (b & y)), (a & ~y, (a & y) | (b & ~y))])
            av, bv = weight(*v, t - 1), weight(*w, t - 1)
            if max(av, bv) <= 1 << (t - 1):
                options.setdefault((v, w), (abs(av - bv), k))
        for (v, w), (_, k) in sorted(options.items(), key=lambda x: x[1]):
            if go(*v, t - 1) and go(*w, t - 1):
                win[a, b, t] = k
                return True
        return False

    x, y = (full, 0) if e else (0, full)
    assert not go(x, y, depth - 1) and go(x, y, depth)
    go.cache_clear()
    # Enumerate genuine answers from the partitions, reconstructing
    # disagreement counts from the transcript only.
    check = {
        k: [
            any(sum(bool(c & k & (1 << i)) for i in range(6)) > 1 for c in p)
            for p in pats
        ]
        for k in yes
    }
    counts = Counter()
    used = set()
    for trial in range(len(pats)):
        for lie in range(-1, depth if e else 0):
            costs = [0] * len(pats)
            t = depth
            while sum(h <= e for h in costs) > 1:
                a = sum(1 << j for j, h in enumerate(costs) if h < e)
                b = sum(1 << j for j, h in enumerate(costs) if h == e)
                key = a, b, t
                used.add(key)
                k = win[key]
                values = check[k]
                received = values[trial] ^ (lie == depth - t)
                costs = [c + int(y != received) for c, y in zip(costs, values)]
                t -= 1
            assert costs[trial] <= e
            counts[depth - t] += 1
    assert max(counts) == depth
    return {
        "exactly_two": exact,
        "lies": e,
        "size": len(pats),
        "yes_by_size": sorted({(k.bit_count(), y.bit_count()) for k, y in yes.items()}),
        "depth": sorted(counts.items()),
        "table": [[a, b, t, win[a, b, t]] for a, b, t in sorted(used)],
    }


def run(times, inputs):
    return {"trees": [solve(exact, e) for e in range(2) for exact in (True, False)]}
