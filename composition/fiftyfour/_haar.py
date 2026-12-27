"""Critical Haar means. Coordinate 0 is the constant and levels use heap indices."""

from fractions import Fraction as F
from functools import cache
from itertools import accumulate
from math import comb

import numpy as np


def indicator(m, x):
    return [0] + [(1 << h) + (x >> (m - h)) for h in range(m)]


def vector(m, x):
    v = np.zeros(1 << m, dtype=np.int64)
    v[0] = 1
    for h, k in enumerate(indicator(m, x)[1:]):
        v[k] = 1 - 2 * ((x >> (m - h - 1)) & 1)
    return v


def cost(m, b):
    return list(accumulate([1] + [1 << max(0, j - b) for j in range(m)], initial=0))


def tariff(m, b, t, e):
    if not t:
        return 0, []
    prices = cost(m, b)

    @cache
    def best(k):
        if k <= 0:
            return 0, []
        return min(
            (prices[j] + best(k + t - 1 - j)[0], [j, *best(k + t - 1 - j)[1]])
            for j in range(t, min(m + 1, t + k - 1) + 1)
        )

    v, p = best(e + 1)
    return v, sorted(p, reverse=True)


def gain(m, b, r):
    assert 0 <= b <= m and 0 <= r <= 1 << (m - b)
    if r == 0:
        return F(0)
    h = r.bit_length() - 1
    return b + 1 + h + F(r - (1 << h), 1 << h)


def incidence(m, b, r):
    # Number of groups that attain the largest possible cumulative
    # eigenvalue sum and the stronger, uniform, per-cell guarantee.
    h = r.bit_length() - 1
    k = 1 << h
    a = 1 << (h + b)
    uniform = comb(a, k)
    if r == 1 << (m - b):
        return uniform, uniform
    average = sum(
        comb(a, u) * comb(u, 2 * k - u) * (1 << (2 * u - 2 * k))
        for u in range(k, r + 1)
    )
    return average, uniform


def Walsh(r, n):
    return np.array(
        [[1 - 2 * ((i & j).bit_count() % 2) for j in range(n)] for i in range(r)],
        dtype=np.int64,
    )


def maps(m, b, r, parents):
    # One row per retained prefix, then within-block integer Walsh sums.
    h = r.bit_length() - 1
    n = 1 << h
    t = r - n
    assert len(set(parents)) == len(parents) == n
    q = b + h
    assert 0 <= b <= m and r <= 1 << (m - b)
    leaves = [x for u in parents for x in range(u << (m - q), (u + 1) << (m - q))]
    H = np.array([vector(m, x) for x in leaves])
    L = np.zeros((r, 1 << m), dtype=np.int64)
    L[:n, : (1 << q)] = H[:: 1 << (m - q), : (1 << q)]
    scale = 1
    if t:
        number = t & -t
        scale = n // number
        B = np.kron(np.eye(number, dtype=np.int64), Walsh(t // number, scale))
        L[n:, [u + (1 << q) for u in parents]] = B
        assert np.array_equal(B @ B.T, scale * np.eye(t, dtype=np.int64))
    R = np.zeros((len(H), r), dtype=np.int64)
    R[:, :n] = np.repeat(scale * np.eye(n, dtype=np.int64), 1 << (m - q), axis=0)
    R[:, n:] = H @ L[n:].T
    return leaves, H, L, R, scale
