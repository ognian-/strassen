"""Exact binary query trees before and after the spectrum reaches the reader."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations

import numpy as np


def lowbits(n):
    z = [0] * (1 << n)
    for i in range(1, len(z)):
        m = i & -i
        z[i] = z[i - m] + 3 ** (m.bit_length() - 1)
    return z


def early(n, fibres, ban=None):
    """Unseen, - and + in a ternary transcript. Propagate ambiguous pairs."""
    mul = lowbits(n)
    full = (1 << n) - 1
    N = 3**n
    bad = np.zeros(N, dtype=np.bool_)
    for g in fibres:
        for i, j in combinations(g, 2):
            bad[mul[i & j] + mul[full ^ (i ^ j)]] = True
    # A cylinder with two equivalent completions makes all its parents unsafe.
    steps = [3**j for j in range(n)]
    for s in steps:
        a = bad.reshape(-1, 3, s)
        a[:, 0, :] |= a[:, 1, :] | a[:, 2, :]
    worst = np.zeros(N, dtype=np.int16)
    total = np.zeros(N, dtype=np.int32)
    rows = np.flatnonzero(bad)
    # A single query on a free digit incurs one answer per schedule below.
    count = np.zeros(N, dtype=np.int32)
    for s in steps:
        count += np.arange(N) // s % 3 == 0
    count = 1 << count
    inf = 90
    worst[rows] = inf
    total[rows] = 10**8
    for level in range(1, n + 1):
        active = rows[count[rows] == 1 << level]
        for j, s in enumerate(steps):
            if ban == j:
                continue
            B = active[active // s % 3 == 0]
            x, y = B + s, B + 2 * s
            worst[B] = np.minimum(worst[B], 1 + np.maximum(worst[x], worst[y]))
            total[B] = np.minimum(total[B], (1 << level) + total[x] + total[y])
    # Compute the best uniform total among policies at minimum worst depth.
    # Roll the arrays so the budget may shrink without an additional level cap.
    h = int(worst[0])
    assert h <= n
    budget = np.where(bad, np.int32(10**8), np.int32(0))
    for t in range(1, h + 1):
        active = rows[(worst[rows] <= t) & (count[rows] > (1 << (t - 1)))]
        # Smaller subcubes can just use their globally optimal length.
        nxt = np.where(
            count <= 1 << t, total, np.where(bad, np.int32(10**8), np.int32(0))
        )
        for j, s in enumerate(steps):
            if ban == j:
                continue
            B = active[active // s % 3 == 0]
            nxt[B] = np.minimum(nxt[B], count[B] + budget[B + s] + budget[B + 2 * s])
        budget = nxt
    assert 0 <= total[0] <= budget[0] <= h * (1 << n)
    return [h, int(total[0]), int(budget[0]), int(bad.sum())]


def late(n, S, ban=None):
    columns = [
        sum(1 << i for i, w in enumerate(S) if w >> j & 1) for j in range(n) if ban != j
    ]
    moves = {}

    def cuts(T):
        for j, V in enumerate(columns):
            a = V & T
            if a and a != T:
                yield j, a, T ^ a

    @cache
    def dp(T):
        m = T.bit_count()
        if m <= 1:
            return 0, 0
        h = 10**9
        s = 10**9
        for _, a, b in cuts(T):
            u, v = dp(a)
            x, y = dp(b)
            h = min(h, 1 + max(u, x))
            s = min(s, m + v + y)
        return h, s

    @cache
    def cap(T, h):
        m = T.bit_count()
        if m <= 1:
            return 0
        if dp(T)[0] > h:
            return 10**9
        s, j = min((m + cap(a, h - 1) + cap(b, h - 1), j) for j, a, b in cuts(T))
        moves[T, h] = j
        return s

    T = (1 << len(S)) - 1
    h, t = dp(T)
    assert h <= n
    u = cap(T, h)

    def code(T, h):
        if T.bit_count() <= 1:
            return []
        j = moves[T, h]
        A = T & columns[j]
        assert A and A != T
        return [
            j + int(ban is not None and j >= ban),
            *code(A, h - 1),
            *code(T ^ A, h - 1),
        ]

    tree = code(T, h)
    assert len(tree) + 1 == len(S)
    dp.cache_clear()
    cap.cache_clear()
    return h, t, u, tree


def late_summary(n, groups, ban=None):
    h = b = c = 0
    evidence = sha256()
    dist = Counter()
    for S in groups:
        a, s, t, tree = late(n, S, ban)
        evidence.update(bytes(tree))
        h = max(h, a)
        b += s
        c += t
        dist[a] += 1
    return {
        "by_class": [h, b, c],
        "depths": sorted(dist.items()),
        "digest": evidence.hexdigest(),
    }


def fixed(n, S):
    size = len(S)
    for d in range((size - 1).bit_length(), n + 1):
        for I in combinations(range(n), d):
            z = sum(1 << j for j in I)
            if len({x & z for x in S}) == size:
                return d
    raise AssertionError
