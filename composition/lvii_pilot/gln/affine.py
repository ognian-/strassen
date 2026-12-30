"""Integer affine incidence on a prime grid, including all observation dimensions."""

from collections import Counter
from itertools import combinations, product
from math import comb, prod

import numpy as np


def grids(p, r):
    return tuple(product(range(p), repeat=r))


def frames(p, r, d):
    """One reduced matrix per d-plane of dual coordinates."""
    for pivots in combinations(range(r), d):
        slots = [
            (i, k)
            for i, j in enumerate(pivots)
            for k in range(j + 1, r)
            if k not in pivots
        ]
        for values in product(range(p), repeat=len(slots)):
            out = [[int(j == k) for k in range(r)] for j in pivots]
            for (i, k), v in zip(slots, values, strict=True):
                out[i][k] = v
            yield tuple(map(tuple, out))


def denominator(p, d, e):
    return max(0, (sum(e) + p - 2) // (p - 1) - d)


def rank(matrix, p):
    """Rank over the prime field. All entries in the loop have magnitude <=p^2."""
    a = np.remainder(matrix, p)
    i = 0
    for j in range(a.shape[1]):
        k = np.flatnonzero(a[i:, j])
        if not k.size:
            continue
        a[[i, i + k[0]]] = a[[i + k[0], i]]
        a[i, j:] *= pow(int(a[i, j]), -1, p)
        a[i, j:] %= p
        take = i + k[1:]
        if take.size:
            a[take, j:] = (a[take, j:] - a[take, j, None] * a[i, j:]) % p
        i += 1
        if i == len(a):
            break
    return i


def incidence(p, r, d):
    pts = np.array(grids(p, r))
    codes = p ** np.arange(d)
    m = np.stack([(pts @ np.array(A).T % p) @ codes for A in frames(p, r, d)])
    assert len(m) == prod(p**r - p**i for i in range(d)) // prod(
        p**d - p**i for i in range(d)
    )
    return (
        (m[:, None, :] == np.arange(p**d)[None, :, None])
        .reshape(-1, len(pts))
        .astype(np.int64)
    )


def verify(p, r, d):
    # Rows are the actual fibres. Transform the point coordinates together.
    n = p**r
    if n > 400:
        raise ValueError("the dense certificate is restricted to the small test grids")
    M = incidence(p, r, d)
    assert np.all(M.sum(axis=1) == p ** (r - d))
    assert np.all(M.sum(axis=0) == len(M) // (p**d))
    F = np.array(
        [
            [comb(i, j) * (-1) ** (i - j) if j <= i else 0 for j in range(p)]
            for i in range(p)
        ],
        dtype=np.int64,
    )
    # The input is 0/1 and the l1 row norms of F are at most 2^(p-1).
    if r * (p - 1) >= 62:
        raise OverflowError
    B = M
    for _ in range(r):
        B = (
            (B.reshape(-1, p) @ F.T)
            .reshape(len(M), n // p, p)
            .transpose(0, 2, 1)
            .reshape(len(M), n)
        )
    w = np.array([denominator(p, d, x) for x in grids(p, r)])
    divisor = p**w
    assert np.all(B % divisor == 0)
    # Shuffle the fibre families before choosing pivots to avoid special ordering.
    q = np.arange(len(M)).reshape(-1, p**d).T.ravel()
    assert rank((B // divisor)[q], p) == n
    counts = dict(sorted(Counter(map(int, w)).items()))
    if d == 1:
        assert 2 * int(w.sum()) == r + (n - 1) // (p - 1) * ((r - 1) * (p - 1) - 1)
    return {
        "p": p,
        "r": r,
        "d": d,
        "fibres": len(M),
        "rows_mod_p": counts[0],
        "normalized_rank": n,
        "exponents": counts,
        "index_exp": int(w.sum()),
    }


def run():
    data = [
        verify(p, r, d)
        for p, r in [(2, 4), (2, 5), (3, 3), (3, 4), (5, 3), (7, 3)]
        for d in range(1, r + 1)
    ]
    return {"affine": data}
