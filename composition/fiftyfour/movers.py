"""Minimum lists when the actual fixed neighborhoods are given and u more may move."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import comb

from ..fiftythree.intervals import deficits
from ._hall import slots


def layers(m, F, u):
    """Output tight union, then a maximal-window certificate per distinct core."""
    assert len(F) + u <= m and u > 0
    start = [[] for i in range(m + 1)]
    for i, (l, r) in enumerate(F):
        start[l].append((r, i))
    byend = [0] * (m + 1)
    cand = [[] for q in range(u)]
    for l in range(m, 0, -1):
        for r, i in start[l]:
            byend[r] |= 1 << i
        W = 0
        for r in range(l, m + 1):
            W |= byend[r]
            d = r - l + 1 - W.bit_count()
            if d < 0:
                return W, None
            if d < u:
                cand[d].append((l, r, W))
    tight = 0
    for _, _, W in cand[0]:
        tight |= W
    out = []
    k = len(F) - tight.bit_count()
    for q in range(u):
        high = 0
        C = {}
        for l, r, W in reversed(cand[q]):
            if r > high:
                high = r
                C.setdefault(W & ~tight, (l, r))
        lim = [1, k + 1, 3 * k // 2 + 1][q] if q <= 2 else max(2 * k, 1)
        assert int(q > 0) <= len(C) <= lim
        out.append(C)
    return tight, out


def certificate(k, u, tight, classes):
    if classes is None:
        return {tight: None}
    return {
        S | tight | sum(1 << j for j in T): (T, I)
        for q, C in enumerate(classes, 1)
        for S, I in C.items()
        for T in combinations(range(k, k + u), q)
    }


def price(u, C):
    return 1 if C is None else sum(comb(u, q) * len(c) for q, c in enumerate(C, 1))


def transversal(keys):
    """Independent minimum hitting set on the complete list of failed named tests."""
    simple = []
    for z in sorted(keys, key=int.bit_count):
        if not any(z & a == a for a in simple):
            simple.append(z)

    @cache
    def best(data):
        if not data:
            return 0
        a = data[0]
        v = len(data)
        while a:
            b = a & -a
            a -= b
            v = min(v, 1 + best(tuple(t for t in data if not t & b)))
        return v

    result = best(tuple(simple))
    best.cache_clear()
    return result


def verify(m, k, u):
    W = slots(m)
    stats = Counter()
    allplacements = 0
    impossible = 0
    for F in combinations_with_replacement(W, k):
        L, C = layers(m, F, u)
        cert = certificate(k, u, L, C)
        weight = price(u, C)
        assert weight == len(cert)
        stats[weight] += 1
        keys = set()
        c = sum(1 << w for w in cert)
        for T in product(W, repeat=u):
            allplacements += 1
            Z = deficits(F + T)
            if Z:
                impossible += 1
                keys.add(sum(1 << h for h in Z))
        assert all(q & c for q in keys)
        assert weight == transversal(keys)
        private = 0
        for z, info in cert.items():
            T, I = info if info else ((), None)
            D = deficits(F + tuple(I if k + i in T else (1, m) for i in range(u)))
            t = sum(1 << s for s in D)
            assert t & (1 << z) and not private & t
            private |= t
    return [m, k, u, allplacements, impossible, sorted(stats.items())]


def clusters(k, r):
    # All sharp single-layer counts. Sites are padded at both ends.
    if r == 0:
        F = [(1, 1)] * int(k >= 1) + [(i, i + 1) for i in range(3, 3 * k, 3)]
    elif r == 1:
        F = [(4 * i, 4 * i + 1) for i in range(1, k + 1)]
    elif r == 2:
        F = []
        for i in range(k):
            a = 5 + 10 * (i // 2) + 2 * (i % 2)
            F.append((a, a + 1))
    else:
        F = [(a, a + r - 2) for a in range(r + 2, r + 2 + 3 * k, 3)]
    m = F[-1][1] + r + 3 if F else r + 3
    L, C = layers(m, F, r + 1)
    expect = [int(k > 0), k + 1, 3 * k // 2 + 1][r] if r <= 2 else max(1, 2 * k)
    assert len(C[r]) == expect
    return [m, k, r, L, len(C[r])]


def run(times, inputs):
    ext = []
    for k in range(1, 25):
        m = max(3, 2 * k)
        F = [(1, 1)] + [(i, i + 1) for i in range(2, 2 * k, 2)]
        L, C = layers(m, F, 2)
        assert L == 1 and price(2, C) == k + 2
        ext.append([k, m, F, [sorted(c.items()) for c in C]])
    return {
        "minimum": [
            verify(m, k, u)
            for m in range(1, 6)
            for k in range(m)
            for u in range(1, m - k + 1)
        ],
        "extreme": ext,
        "layers": [clusters(k, r) for k in range(25) for r in range(12)],
    }
