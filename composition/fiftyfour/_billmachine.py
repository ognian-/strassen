"""Minimum memory for license decisions. Count a second inventory only on demand."""

from functools import cache

import numpy as np

from ._licenses import FIRST, N


def minimize(outputs, table):
    colors = np.unique(outputs, return_inverse=True)[1].ravel()
    nxt = np.asarray(table, dtype=np.int32)
    trace = [int(colors.max()) + 1]
    while True:
        ranks = np.column_stack((colors, colors[nxt]))
        col, z = np.unique(ranks, axis=0, return_inverse=True)
        if trace[-1] == len(col):
            return colors, trace
        colors = z.ravel()
        trace.append(len(col))


def award(gains, ties):
    k = max(gains)
    return (
        sum(1 << j for j, z in enumerate(gains) if z == k) if ties else gains.index(k)
    )


def counter(kinds, fees, ties):
    # Money here uses exact common ticks. Histories keep private
    # gains, common gains and gains only achievable together.
    t, f, g, p, q = fees
    assert t > 0 and min(f, g, p, q) >= 0
    a, b, e = max(0, t - p), max(0, t - q), max(0, t - p - q)

    def threshold(F, z):
        return F // z + 1 if z > 0 else 0

    c = threshold(min(f, g), a) if a == b else threshold(f if a > b else g, abs(a - b))
    caps = (
        threshold(f, a),
        threshold(g, b),
        c if 3 in kinds else 0,
        threshold(f + g, e) if 5 in kinds else 0,
    )

    def add(u, k):
        x, y, v, h = u
        return (
            min(caps[0], x + int(k in (1, 4))),
            min(caps[1], y + int(k in (2, 4))),
            min(caps[2], v + int(k == 3)),
            min(caps[3], h + int(k == 5)),
        )

    def show(u):
        x, y, v, h = u
        return award(
            [
                0,
                a * (x + v) - f,
                b * (y + v) - g,
                a * x + b * y + max(a, b) * v + e * h - f - g,
            ],
            ties,
        )

    return caps, add, show


def setup(Z, kind):
    assert not np.any(Z[:, -1]) and not np.any(np.diag(Z))
    D = Z[:, :N]
    have = sorted(set(map(int, D.ravel())))
    assert {0, 1, 2} <= set(have)
    # A reset outside the one-kind inventory separates the additive
    # count and the last receipt. Each positive unit is pumpable alone.
    neutral = np.flatnonzero(~D.any(axis=0) & ~D.any(axis=1) & (kind[:N] == 2))
    assert len(neutral) > 0
    first = kind[:N] == 0
    assert not np.any(D[np.ix_(first, first)])
    return have, int(neutral[0]), first


def row_count(Z, one):
    # Project transition symbols to an arbitrary partition of the unit
    # types, then count distinct outgoing rows.
    A = np.unique(Z[:, :N], axis=0)
    B = np.unique(Z[:, :N][one], axis=0)

    @cache
    def number(key, only=False):
        table = np.asarray(key, dtype=np.int32)
        return len(set(map(bytes, table[B if only else A])))

    return number


def project(Z, kind, fees, ties=False):
    K, hub, one = setup(Z, kind)
    caps, add, show = counter(K, fees, ties)
    U = [(0, 0, 0, 0)]
    index = {U[0]: 0}
    T = []
    O = []
    for a in U:
        O.append(show(a))
        L = []
        for k in K:
            b = add(a, k)
            if b not in index:
                index[b] = len(U)
                U.append(b)
            L.append(index[b])
        T.append(L)
    colors, trace = minimize(O, T)
    next_class = {}
    for i, c in enumerate(colors):
        v = [0] * 6
        for k, j in zip(K, T[i], strict=True):
            v[k] = int(colors[j])
        key = tuple(v)
        assert next_class.setdefault(c, key) == key
    count = row_count(Z, one)
    n = sum(count(r) for r in next_class.values())
    extra = count(next_class[colors[0]], True)
    return [n, n + extra], trace, caps, hub


def direct(Z, kind, fees, ties=False):
    K, _hub, one = setup(Z, kind)
    _caps, add, show = counter(K, fees, ties)
    rows, idx = np.unique(Z[:, :N], axis=0, return_inverse=True)
    idx = idx.ravel()
    symbols = sorted(
        {(tuple(map(int, rows[:, j])), int(idx[j]), bool(one[j])) for j in range(N)}
    )
    # Every incoming letter retained by the quotient has a real site.
    initial = ((0, 0, 0, 0), int(idx[FIRST[0]]), True)
    S = [initial]
    index = {initial: 0}
    D = []
    O = []
    for x, i, m in S:
        line = []
        O.append((show(x), m))
        for col, j, b in symbols:
            y = (add(x, col[i]), j, m and b)
            if y not in index:
                index[y] = len(S)
                S.append(y)
            line.append(index[y])
        D.append(line)
    return [minimize([2 * z + int(s and a) for z, a in O], D)[1] for s in (False, True)]
