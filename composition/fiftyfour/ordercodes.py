"""Minimum disclosure needed to attain the fully informed two-position bill."""

import heapq
from functools import cache
from itertools import combinations
from math import comb

import numpy as np

from ._pack import SIZES, Price, pools
from ._packtrees import bits
from .midpoints import standard


def codes(weights):
    queue = [(v, {i: ""}) for i, v in enumerate(weights)]
    nodes = [(v, k, t) for k, (v, t) in enumerate(queue)]
    heapq.heapify(nodes)
    r = len(nodes)
    while len(nodes) > 1:
        a, _, u = heapq.heappop(nodes)
        b, _, v = heapq.heappop(nodes)
        S = {k: str(j) + x for j, Z in enumerate([u, v]) for k, x in Z.items()}
        heapq.heappush(nodes, (a + b, r, S))
        r += 1
    d = nodes[0][2]
    return sum(len(d[i]) * k for i, k in enumerate(weights)), [
        d[i] for i in range(len(d))
    ]


def scan(B, masks):
    H = B.hits()

    @cache
    def step(M):
        for i, k in enumerate(masks):
            if k & M == M:
                return 0, 1, 0, i
        return min(
            (a + d + M.bit_count(), b + e, 1 + max(c, f), [j, u, v])
            for j, T in enumerate(H)
            if 0 < (M & T) < M
            for a, b, c, u in [step(M & T)]
            for d, e, f, v in [step(M & ~T)]
        )

    return step(B.U)


def certificate(B):
    K = len(B.E)
    v = B.by == B.by.min(axis=1, keepdims=True)
    u = (np.uint64(1) << np.arange(K, dtype=np.uint64)) @ v
    Z, I, C = np.unique(u, return_counts=True, return_index=True)
    bank = {int(z): [int(c), B.P[i].tolist()] for z, i, c in zip(Z, I, C) if z}
    n = B.n
    w = list(bank)
    triangle = len(w) < K
    full = codes([1] * K)[0]
    pair = standard(n, "pair")[0]
    if triangle:
        c = 372 % n
        J = [j for j in range(n) if j != c]
        s = (n - 1) // 2
        Q = list(zip(J[::2], J[1::2]))
        L = Q + [E for E in combinations(J, 2) if E not in Q]
        w = [
            sum(1 << j for j, E in enumerate(B.E) if set(E) <= set(T) | {c}) for T in L
        ]
        assert set(w) == set(bank) and n in (7, 9) and B.t == 2
        # The shortest labels are given to the edges of a perfect matching.
        groups = w[:s] + [1 << B.E.index(T) for T in L[s:]]
        assert n - 1 == 2 * s and len(w) == comb(n - 1, 2)
    else:
        assert set(w) == {1 << j for j in range(K)}
        groups = w
    assert sum(groups) == B.U and sum(q.bit_count() for q in groups) == K
    x, prefix = codes([q.bit_count() for q in groups])
    a, b, h, T = scan(B, w)
    assert b == len(w) and a == pair - (2 * (n - 2) + 3 if triangle else 0)
    assert n == 2 or h == n - 1 - int(triangle)
    si = b * (B.s + 1) + (bits(n) + 1) * (b - 1)
    pi = b * (B.s + 1) + x
    return {
        "size": [n, B.t, B.m],
        "pair": B.pair,
        "ideal": [full, pair],
        "symbols": len(w),
        "send": [x, pi, B.pair + B.m * x + pi],
        "scan": [a, si, h, B.pair + a * B.m + si],
        "tree": T,
        "witness": [[q, *bank[q], g, e] for q, g, e in zip(w, groups, prefix)],
    }


def run(times, inputs):
    return [certificate(Price(n, t, pools(n))) for n in SIZES for t in (2, 3, 4, 5)]
