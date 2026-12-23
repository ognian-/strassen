"""Uniform lower quotas on every depot at the incumbent store count."""

from collections import Counter
from functools import reduce
from itertools import combinations
from operator import or_

from ..fortythree.search import placements


def allocate(cost, limit, L):
    # Allocate L distinct witnesses per centre. All other duties use their cheapest centre.
    n = len(cost[0])
    base = [min(q) for q in zip(*cost)]
    dp = {(0, 0, 0): (0, [])}
    for j in sorted(range(n), key=lambda j: min(v[j] for v in cost)):
        new = dp.copy()
        for state, (fee, path) in dp.items():
            for i, v in enumerate(cost):
                if v[j] > limit or state[i] == L:
                    continue
                x = list(state)
                x[i] += 1
                x = tuple(x)
                q = fee + v[j] - base[j]
                if x not in new or q < new[x][0]:
                    new[x] = (q, path + [[i, j]])
        dp = new
        if (L, L, L) in dp and not dp[L, L, L][0]:
            break
    z, path = dp[L, L, L]
    return [sum(base) + z, path]


def hall(tag, groups, quotes):
    # Focus on the minimum-size incumbent with no exchanges.
    (n, (c, key)), edit = next((k, e) for k, e in groups.items() if not any(e))
    rows = list(zip(*(quotes(m) for m, w in key for _ in range(w))))
    full = (1 << n) - 1
    log = []
    target = None
    for R in sorted(set(x for row in rows for x in row)):
        masks = [sum(1 << j for j, x in enumerate(r) if x <= R) for r in rows]
        if reduce(or_, masks) != full:
            continue
        buckets = Counter()
        winner = None
        top = 0
        for i, j, k in combinations(range(len(masks)), 3):
            a, b, d = masks[i], masks[j], masks[k]
            if a | b | d != full:
                continue
            val, t = min(
                (x.bit_count() // q, t)
                for t, (x, q) in enumerate(
                    [
                        (a, 1),
                        (b, 1),
                        (d, 1),
                        (a | b, 2),
                        (a | d, 2),
                        (b | d, 2),
                        (full, 3),
                    ]
                )
            )
            buckets[val, t] += 1
            if val > top:
                top = val
                first = [i, j, k]
            if target and val >= target:
                data = [rows[u] for u in (i, j, k)]
                if winner and sum(min(t) for t in zip(*data)) >= winner[0]:
                    continue
                bill, w = allocate(data, R, target)
                if winner is None or bill < winner[0]:
                    winner = [bill, [i, j, k], w]
        if not buckets:
            continue
        if target is None and (top + 1) * 3 > n:
            bill, w = allocate([rows[u] for u in first], R, top)
            winner = [bill, first, w]
        log.append([R, top, sorted(buckets.items()), winner])
        if target is None:
            target = top + 1
            if target * 3 > n:
                break
        if winner:
            break
    return [tag, n, c, log]


def run(times, inputs):
    return placements(hall)
