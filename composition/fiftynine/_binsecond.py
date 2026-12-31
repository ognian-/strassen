"""Two erased addresses. Construct a binary proposal and recheck over Z."""

from collections import Counter
from itertools import combinations

import numpy as np
from gmpy2 import gcd, invert, mpz

from ..fiftyfive import _oddminor as om


def binary(B):
    # Old two entrant relations, followed by every unused address.
    n = B.n
    sp = sorted(set(range(len(B.U))) - set(B.physical))
    inv = om.inverse(B.U[B.physical[:n]], bits=2)
    M = om.exact(B.U[B.physical[n:] + sp], inv) & 1
    m = len(M)
    # The last column is the origin. Every potential old loss must have
    # a distinct nonzero signature even if paired with a second loss.
    A = np.zeros((m, n + 3), np.int32)
    A[:, :n] = M
    A[0, n] = A[1, n + 1] = 1
    code = 2 * A[1] + A[0]
    groups = np.bincount(code, minlength=4).tolist()
    groups[0] -= 1
    histogram = sorted(Counter(x.bit_count() for x in om.enc(A[2:, :-1].T)).items())
    records = []
    while True:
        _x, l = np.unique(code, return_inverse=True)
        s = np.bincount(l)
        w = np.flatnonzero(s[l] > 1)
        if not len(w):
            break
        R = A[2:, w]
        f = R + 2 * l[w]
        U = f + 2 * len(s) * np.arange(m - 2)[:, None]
        t = np.bincount(U.ravel(), minlength=(m - 2) * len(s) * 2).reshape(m - 2, -1)
        charges = (t * (t - 1)).sum(axis=1) // 2
        j = int(np.argmin(charges))
        old = int((s[l[w]] - 1).sum() // 2)
        assert charges[j] < old
        records.append([old, sp[j], int(np.count_nonzero(code[:-1] == 0))])
        assert len(records) < 28
        code = 2 * code + A[2 + j]
    return groups, records, histogram


def adjugate(B, U, bits=20):
    # d is already known. A column norm bound on A^-1 now halves the lift.
    n = B.n
    A = B.U[B.physical[:n]]
    inv = om.inverse(A, bits)
    mask = (1 << bits) - 1
    m = B.h * int(np.max(abs(U))) * B.d
    q = mpz(1)
    parts = []
    r = U.copy()
    V = inv.astype(float)
    W = A.astype(float)
    assert int(np.max(abs(A))) * n * mask < 2**53
    while q <= 2 * m:
        assert int(np.max(abs(r))) * n * mask < 2**53
        t = (r @ V).astype(np.int64) & mask
        v = r - (t @ W).astype(np.int64)
        assert not np.any(v & mask)
        parts.append(t)
        r = v >> bits
        q <<= bits

    def unpack(digits):
        v = mpz(0)
        for t in reversed(digits):
            v = (v << bits) + t
        z = (v * B.d + q // 2) % q - q // 2
        assert abs(z) <= m
        return z

    x = np.array(parts, dtype=np.int64)
    return [[unpack(row) for row in s.T.tolist()] for s in x.transpose(1, 0, 2)]


def relations(B, extra):
    d = B.d
    Z = invert(B.G[B.z], d)

    def lifted(s):
        v = (s[B.z] * Z) % d
        r = [b - v * a for a, b in zip(B.G, s, strict=True)]
        assert all(not x % d for x in r)
        return [x // d for x in r]

    W = lifted(B.H)
    assert all(gcd(x, y) == t for x, y, t in zip(B.G, W, B.index, strict=True))
    out = [B.G, W]
    for v in adjugate(B, B.U[extra]):
        out.append(lifted([*v, mpz(0), mpz(0)]))
    return list(zip(*out, strict=True))


def prices(X):
    # In order of release take the gcd of all two-row minors. For small
    # current g, cache the projections of the extra columns modulo g.
    def drop(p, q, i, j):
        return p[i] * q[j] - p[j] * q[i]

    pairs = Counter()
    first = {}
    missed = []
    entries = {}

    def table(d):
        if d not in entries:
            entries[d] = [tuple(int(x % d) for x in u) for u in X]
        return entries[d]

    L = len(X[0])
    for i, j in combinations(range(len(X)), 2):
        a, b = X[i], X[j]
        g = abs(drop(a, b, 0, 1))
        if g == 1:
            pairs[0] += 1
            first.setdefault(0, [i, j])
            continue
        for k in range(2, L):
            if k > 2 and 1 < g <= 32:
                y = table(int(g))
                a, b = y[i], y[j]
            for t in range(k):
                g = gcd(g, drop(a, b, t, k))
                if g == 1:
                    break
            if g == 1:
                pairs[k - 1] += 1
                first.setdefault(k - 1, [i, j])
                break
        else:
            missed.append([i, j, int(g)])
    return [[k, v, first[k]] for k, v in sorted(pairs.items())], missed
