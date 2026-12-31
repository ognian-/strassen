"""Simultaneous rank histograms for a binary and a ternary receiver."""

from functools import cache
from itertools import combinations, pairwise, product
from math import comb

import numpy as np


@cache
def gaussian(n, k, q):
    if k < 0 or k > n:
        return 0
    if not k or k == n:
        return 1
    return gaussian(n - 1, k - 1, q) + q**k * gaussian(n - 1, k, q)


@cache
def incidence(k, q):
    """Subspaces, including zero and the whole space, sorted by dimension."""
    cells = []
    cuts = [0]
    powers = q ** np.arange(k, dtype=np.int64)
    for r in range(k + 1):
        a = np.zeros((gaussian(k, r, q), q**k), np.float64)
        coeff = np.array(list(product(range(q), repeat=r)), np.int64)
        t = 0
        for piv in combinations(range(k), r):
            template = np.zeros((r, k), np.int64)
            free = []
            for i, j in enumerate(piv):
                template[i, j] = 1
                free.extend((i, b) for b in range(j + 1, k) if b not in piv)
            for values in product(range(q), repeat=len(free)):
                for (i, j), v in zip(free, values, strict=True):
                    template[i, j] = v
                a[t, ((coeff @ template) % q) @ powers] = 1
                t += 1
        assert t == len(a) and np.all(a.sum(axis=1) == q**r)
        cells.append(a)
        cuts.append(cuts[-1] + t)
    return np.vstack(cells), [slice(x, y) for x, y in pairwise(cuts)]


def distribution(dual, k, n):
    """Each point retains its position in both fields, once per physical slot."""
    x = np.zeros((2**k, 3**k), np.float64)
    for row in zip(*[u[:n] for u in dual[:k]], strict=True):
        i, j = (sum(int(v % q) * q**t for t, v in enumerate(row)) for q in (2, 3))
        x[i, j] += 1
    A, left = incidence(k, 2)
    B, right = incidence(k, 3)
    # Entries are sums of disjoint 0/1 contributions from at most n positions.
    counts = ((A @ x) @ B.T).astype(np.int32)
    assert counts.min() >= 0 and counts.max() == n < 2**53
    moments = {}
    for i, rows in enumerate(left):
        for j, cols in enumerate(right):
            h = np.bincount(counts[rows, cols].ravel()).tolist()
            moments[i, j] = [
                sum(v * comb(t, m) for t, v in enumerate(h) if v)
                for m in range(1, k + 1)
            ]
    out = []
    for m in range(1, k + 1):
        det = {}
        for i in range(k + 1):
            for j in range(k + 1):
                det[i, j] = moments[i, j][m - 1] - sum(
                    v * gaussian(k - s, i - s, 2) * gaussian(k - t, j - t, 3)
                    for (s, t), v in det.items()
                )
                assert det[i, j] >= 0
                if max(i, j) > m:
                    assert det[i, j] == 0
        assert sum(det.values()) == comb(n, m)
        a = sum(v for (i, _), v in det.items() if i == m)
        b = sum(v for (_, j), v in det.items() if j == m)
        out.append(
            {
                "drops": m,
                "ranks": [[det[i, j] for j in range(m + 1)] for i in range(m + 1)],
                "eligible": [a, b, det[m, m]],
                "tested": comb(n, m),
                "independence_difference": det[m, m] * comb(n, m) - a * b,
            }
        )
    return out


def determinant(a):
    if len(a) == 1:
        return a[0][0]
    return sum(
        (-1) ** i * x * determinant([r[:i] + r[i + 1 :] for r in a[1:]])
        for i, x in enumerate(a[0])
    )


def study(B):
    out = []
    for k in (4, 5):
        h = distribution(B.dual, k, B.n)
        j = next(
            i
            for i in range(B.n - k + 1)
            if determinant([r[i : i + k] for r in B.dual[:k]]) % 2
        )
        v = int(abs(determinant([r[j : j + k] for r in B.dual[:k]])))
        if k == 4 and B.p <= 7:
            assert j == 0 and v % 3 == 0
        out.append(
            {
                "enter": B.add[:k],
                "profiles": h,
                "first_consecutive_odd": [j, v],
            }
        )
    return out
