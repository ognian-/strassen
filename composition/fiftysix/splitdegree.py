"""Observing the bridge endpoints of noncrossing diagrams on displaced sites."""

from collections import Counter
from functools import cache
from itertools import combinations
from math import comb
from time import perf_counter

import numpy as np
from sympy import Matrix
from sympy.polys.matrices import DomainMatrix

from ..fiftyfive.ulamrank import diagrams, matrix, smith, tag_sites
from ._oriented import hnf


def count(L, k):
    return comb(L, k) - (comb(L, k - 1) if k else 0)


@cache
def partial(L, j):
    # Every remaining endpoint goes to a new terminal site in reverse order.
    pairings = tuple(
        tuple((a, b) for a, b in d if b < L)
        for d in diagrams(L - j)
        if all(a < L for a, b in d)
    )
    assert len(pairings) == count(L, j)
    T = tuple(combinations(range(L), j))
    loc = {t: i for i, t in enumerate(T)}
    M = np.zeros((len(T), len(pairings)), dtype=np.int64)
    for k, d in enumerate(pairings):
        for x in range(1 << j):
            C = tuple(sorted(e[(x >> i) & 1] for i, e in enumerate(d)))
            M[loc[C], k] = (-1) ** x.bit_count()
    return T, M


@cache
def lifts(L, j):
    T, M = partial(L, j)
    base = {t: i for i, t in enumerate(T)}
    layers = [(np.array(T, dtype=np.int64), M)]
    for i in range(1, (L - 2 * j) // 2 + 1):
        U = tuple(combinations(range(L), j + i))
        X = np.array([M[[base[s] for s in combinations(u, j)]].sum(axis=0) for u in U])
        layers.append((np.array(U, dtype=np.int64), X))
    return layers


def observation(P, j):
    V = []
    for T, M in lifts(len(P), j):
        u, Y = np.unique(np.array(P)[T].sum(axis=1), return_inverse=True)
        A = np.zeros((len(u), M.shape[1]), dtype=np.int64)
        np.add.at(A, Y, M)
        V.append(A)
    return np.vstack(V)


def rank(A):
    if isinstance(A, Matrix):
        return DomainMatrix.from_Matrix(A).rank()
    return DomainMatrix.from_list_sympy(*A.shape, A.tolist()).rank()


def bridge_rank(n, P):
    r = n - len(P)
    total = 0
    size = 0
    for j in range(max(0, len(P) - n // 2), len(P) // 2 + 1):
        h = len(P) - 2 * j
        b = count(r, (r - h) // 2)
        A = observation(P, j)
        total += b * rank(A)
        size += b * A.shape[1]
    assert size == count(n, n // 2)
    return total


def canonical(S):
    U = tuple(i - S[0] for i in S)
    return min(U, tuple(U[-1] - i for i in reversed(U)))


def bound(P):
    k = len(P) // 2
    D = sum(P[-k:]) - sum(P[:k]) - k
    return D // (2 - len(P) % 2) + 1


def upper(N=18):
    survivors = set()
    out = []
    for L in range(6, 10):
        now = set()
        k = L // 2
        d = count(L, k)
        cuts = Counter()
        for U in combinations(range(1, N), L - 1):
            P = (0, *U)
            if canonical(P) != P:
                continue
            if bound(P) < d:
                cuts["span"] += 1
                continue
            if L > 6 and any(
                canonical(P[:j] + P[j + 1 :]) not in survivors for j in range(L)
            ):
                cuts["subset"] += 1
                continue
            A = observation(P, k)
            if (len(A) + 1) // (2 - L % 2) < d or rank(A) < d:
                cuts["rank"] += 1
                continue
            now.add(P)
        survivors = now
        out.append(
            {
                "length": L,
                "excluded": dict(sorted(cuts.items())),
                "possible": [
                    sum(S[-1] < n for S in survivors) for n in range(6, N + 1, 2)
                ],
                "first": min(survivors, default=None),
            }
        )
    return out


EXAMPLES = (
    (0, 1, 2, 3, 4),
    (0, 1, 2, 4, 5, 7),
    (0, 1, 2, 3, 4, 7, 8),
    (0, 1, 2, 3, 4, 7, 8),
    (0, 1, 2, 3, 4, 7, 12, 13),
    (0, 1, 2, 3, 4, 7, 12, 13),
    (0, 1, 2, 3, 4, 7, 12, 13),
    (0, 1, 2, 3, 7, 11, 14, 17, 19),
)


def certify(P):
    out = []
    # j=0 has the single constant as a unit pivot.
    for j in range(1, len(P) // 2 + 1):
        B = observation(P, j)
        H = hnf(B)
        assert H == Matrix.eye(count(len(P), j)), (P, j, H.shape)
        out.append([j, *B.shape])
    return out


def menus(m):
    n = 2 * m
    results = {}
    for b in (1, 2):
        data = []
        for S in combinations(range(n), b):
            if tuple(n - 1 - j for j in reversed(S)) < S:
                continue
            P = tuple(i for i in range(n) if i not in S)
            d = bridge_rank(n, P)
            if m <= 5:
                factors = smith(matrix(tag_sites(m, S)))
                assert len(factors) == d
            data.append([*S, d])
        results[str(b)] = data
    suffix = []
    for s in range(1, m + 1):
        d = rank(matrix([i + int(i >= n - s) * n * n for i in range(n)]))
        suffix.append(d)
    results["terminal"] = suffix
    return results


def run(times, inputs):
    result = {}
    stamp = perf_counter()
    result["examples"] = [
        {"slots": 2 * m, "fixed": P, "layers": certify(P)}
        for m, P in enumerate(EXAMPLES, 3)
    ]
    result["upper"] = upper()
    times["thresholds"] = perf_counter() - stamp
    for m in range(3, 8):
        stamp = perf_counter()
        result[str(2 * m)] = menus(m)
        times[str(2 * m)] = perf_counter() - stamp
    return result
