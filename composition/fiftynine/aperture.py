"""F_3 versus height one on physical translated taps, with origin and erasure prices."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, pairwise, product
from math import gcd

import numpy as np

from ..lvii_pilot.niven import units
from ._respond import table


def folded(m, which):
    n = 2 * m
    actions = [
        (2 * g, h)
        for g in units(m)
        for h in units(n)
        if 2 * g < m and (h < m or which == "aligned")
    ]
    if which == "independent":
        starts = list(product(range(0, n, 2), range(n)))
    elif which == "aligned":
        starts = [(k, k) for k in range(0, n, 2)]
    else:
        assert which == "fixed"
        starts = [(0, 0)]
    points = np.array(
        [[a, b, c, d] for (a, c), (b, d) in product(starts, actions)], np.int32
    )
    X, Y = (
        points[:, i, None] + points[:, i + 1, None] * np.arange(n + 1) for i in (0, 2)
    )

    def flip(z):
        return np.minimum(z % n, (-z) % n)

    return points, flip(X), flip(Y)


def distances(m, idx, X, Y):
    v = np.asarray(idx, np.int16)
    Z = v[0, X, Y]
    Z[:, -1] = v[1, X[:, 0], Y[:, 0]]
    return Z.T.copy()


def calendar(m):
    n = 2 * m
    U = units(n)
    # Normalize the first purchased address. Count movement around the
    # installed interval order on every physical lift.
    keys = {a: i for i, a in enumerate(U)}

    def walk(v):
        return sum(
            min((keys[a] - keys[b]) % len(U), (keys[b] - keys[a]) % len(U))
            for a, b in pairwise(v)
        )

    for k in range(1, 5):
        for days in combinations(range(1, 5), k):
            for rest in product(U, repeat=k - 1):
                labels = (1, *rest)
                at = tuple(d * a % n for d, a in zip(days, labels, strict=True))
                travel, L = min(
                    (walk(v), v) for v in [tuple(a * b % n for a in labels) for b in U]
                )
                changes = sum(a != b for a, b in pairwise(L))
                yield (
                    days,
                    labels,
                    at,
                    (days[-1], len(days), changes, len(set(L)), travel),
                    L,
                )


def play(m, which, banks, board):
    points, X, Y = folded(m, which)
    idx = [distances(m, t, X, Y) for t, l in banks]
    n = 2 * m
    U = units(n)

    @cache
    def canon(at):
        return min(tuple(sorted(x * a % n if x < n else n for x in at)) for a in U)

    @cache
    def report(at):
        if not at:
            return (0, 0)
        return tuple(int(np.maximum.reduce([z[k] for k in at]).min()) for z in idx)

    def bill(at, lost):
        return tuple(
            min(x)
            for x in zip(
                *(report(canon(v)) for v in combinations(at, len(at) - lost)),
                strict=True,
            )
        )

    offsets = []
    if which == "independent":
        hist = Counter()
        for u, v in combinations_with_replacement(range(n), 2):
            r = bill((u, v), 0)
            d = gcd(v - u, m) if (u + v) % 2 else 0
            if d:
                a = m - (d - 1) // 2
                assert r == tuple(t[0][a - 1][a] for t, _l in banks)
            else:
                assert r == (0, 0)
            hist[(d, *r)] += 1
        offsets = [[*v, c] for v, c in sorted(hist.items())]
    stats = {}
    comparisons = Counter()
    for days, labels, at, cost, L in board:
        for origin in range(1 + int(which == "independent")):
            names = at + (n,) * origin
            for lost in range(2):
                key = origin, lost, *cost
                a = bill(names, lost)
                group = stats.setdefault(key, [[0, 0, None], [0, 0, None], 0])
                for i, z in enumerate(a):
                    if z > group[i][0]:
                        group[i] = [z, 0, [list(days), list(L)]]
                    if z == group[i][0] and z:
                        group[i][1] += 1
                if len(days) == 4 and lost:
                    comparisons[(origin, *a)] += 1
    # Record the best four-day damaged values under each change allowance,
    # including simultaneous success on the two observers.
    top = []
    for origin in range(1 + int(which == "independent")):
        for change in range(4):
            scores = []
            for days, labels, at, cost, L in board:
                if len(days) != 4 or cost[2] > change:
                    continue
                scores.append((bill(at + (n,) * origin, 1), cost[4], L))
            best = [max(z[0][i] for z in scores) for i in range(2)]
            hits = [[t for t in scores if t[0][i] == best[i]] for i in range(2)]
            common = sum(list(t[0]) == best for t in scores)
            row = []
            for i, h in enumerate(hits):
                walk, word = min((t[1], t[2]) for t in h)
                calls = tuple(a * j % n for j, a in enumerate(word, 1)) + (n,) * origin
                Z = np.sort(idx[i][list(calls)], axis=0)[-2, :]
                j = int(Z.argmin())
                assert Z[j] == best[i]
                row.append(
                    [
                        best[i],
                        len(h),
                        walk,
                        word,
                        points[j].tolist(),
                        idx[i][list(calls), j].tolist(),
                    ]
                )
            top.append([origin, change, len(scores), common, row])
    return {
        "phase": which,
        "histories": len(points),
        "pairs": offsets,
        "damaged": top,
        "all": [
            [list(z), t[:2]] for z, t in sorted(stats.items()) if t[0][0] or t[1][0]
        ],
        "distinct_damaged": len(comparisons),
    }


def run(times=None, inputs=None):
    out = []
    for m in (15, 21):
        banks = [table(m, k) for k in (False, True)]
        board = list(calendar(m))
        out.append(
            {
                "m": m,
                "labels": [L for t, L in banks],
                "phases": [
                    play(m, which, banks, board)
                    for which in ("independent", "aligned", "fixed")
                ],
            }
        )
    return out
