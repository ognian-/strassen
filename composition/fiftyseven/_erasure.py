"""Common integral coordinates of the cyclic chains, with or without a chart."""

from functools import lru_cache
from itertools import combinations
from math import gcd


def labels(p, h):
    return [
        (0, 0),
        *[(i, x) for i in range(1, h + 1) for x in range((p - 1) * p ** (i - 1))],
    ]


def unit(p, i, r, j):
    if not i:
        return 1
    m = p ** (i - 1)
    return m * (p * int((j - r) % (p * m) == 0) - int((j - r) % m == 0))


def normal(p, h, a, t):
    """Inverse of the unit-triangular chart; a indexes L_s, t is precision."""
    B = labels(p, h)
    n = p**h
    mod = [p ** min(t, h - (a if not i else i)) for i, r in B]

    @lru_cache(None)
    def row(k):
        i, r = B[k]
        m = p**i
        step = m // p
        d = m - step
        V = [0] * n
        V[k] = 1
        for j, (b, y) in enumerate(B):
            if b <= i:
                continue
            u = int(y % m == r) - int(i > 0 and y % m >= d and (y - r) % step == 0)
            if u:
                V = [x - u * z for x, z in zip(V, row(j), strict=True)]
        return V

    A = list(zip(*(row(k) for k in range(n)), strict=True))
    return mod, A


def plus(V, W, D):
    return tuple((v + w) % d for v, w, d in zip(V, W, D, strict=True))


def mult(V, x, D):
    return tuple((x * v) % d for v, d in zip(V, D, strict=True))


def span(A, n, D):
    return {mult(A, x, D) for x in range(n)}


def kernel(p, i, a):
    return p ** (a if not i else (int(a > 0) if i == 1 else i - 1))


def extra(p, a, X, Y):
    (i, x), (j, y) = sorted([X, Y])
    assert (i, x) != (j, y)
    if i < 2 and j < 2:
        return int(not a)
    if i == j:
        assert j >= 2
        return int((x - y) % p ** (j - 1) == 0 or (a > 0 and j == 2 and p == 2))
    if i == 1 and j == 2 and a >= 2:
        return int(p == 2 or x == y % p)
    return 0


def quoted(p, h, a):
    n = p**h
    B = labels(p, h)
    K = [kernel(p, i, a) for i, _ in B]
    fees = []
    for i, j in combinations(range(n), 2):
        u, v = sorted([K[i], K[j]])
        b = p ** extra(p, a, B[i], B[j])
        k = u * v * b
        # The common subgroup has size b. It exhausts the smaller one
        # precisely in the nested cases.
        pos = k if b * v < n else (k - u if u < v else k - u - v + 1)
        fees.append((i, j, k, pos))
    singles = sum(k - 1 for k in K)
    two = sum(k - K[i] - K[j] + 1 for i, j, k, _ in fees)
    return K, fees, [1 + singles + two, two]


def class_order(v, D):
    return max(d // gcd(d, x) for d, x in zip(D, v, strict=True))
