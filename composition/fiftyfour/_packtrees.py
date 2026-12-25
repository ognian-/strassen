"""Group prices, charged separation disclosures, and row-length decision trees."""

import math
from collections import Counter
from fractions import Fraction as F
from functools import cache


def bits(k):
    return (k - 1).bit_length()


def direct(B, mode, signals):
    choice = [-1] * len(B.E)
    rows = []
    for d, M in signals.items():
        w, j, r = B.leaf(M)
        rows.append([d, M, w, B.P[j].tolist(), r])
        for u in range(len(choice)):
            if M >> u & 1:
                assert choice[u] == -1
                choice[u] = j
    assert min(choice) >= 0
    data = B.ledger(choice)
    return [mode, sum(data), data, rows]


def prune(bank):
    # Rows (slope, service, setup, height, tree). Retain the operating tie
    # at a positive crossing by preferring fewer bits and then less height.
    L = {}
    for s, fee, p, k, T in bank:
        if s not in L or (fee + p, k, p) < L[s][:3]:
            L[s] = fee + p, k, p, fee, T
    hull = []
    for s in sorted(L, reverse=True):
        z, k, p, fee, T = L[s]
        while hull:
            a, r, b, q, *_ = hull[-1]
            cross = F(z - b - q, r - s)
            if cross > a:
                break
            hull.pop()
        hull.append((cross if hull else F(0), s, fee, p, k, T))
    return hull


def best(curve, x=1):
    return next(z for z in reversed(curve) if z[0] <= x)


def plans(B, mode, force=False):
    scan = mode == "scan"
    if scan:
        endings = B.hits()
    else:
        classes = (
            B.gaps(mode == "cycle")
            if mode != "single"
            else {i: 1 << i for i in range(len(B.E))}
        )
        parts = list(classes.values())

    @cache
    def signals(M):
        if scan:
            return [
                (j, M & T, M & ~T) for j, T in enumerate(endings) if 0 < (M & T) < M
            ]
        blocks = [T for T in parts if T & M]
        cuts = []
        for i in range(1, 1 << (len(blocks) - 1)):
            K = sum(w for j, w in enumerate(blocks[1:]) if i >> j & 1)
            cuts.append([K, K, M ^ K])
        return cuts

    @cache
    def opt(M):
        candidates = []
        way = signals(M)
        if not force or not way:
            fee, j, _ = B.leaf(M)
            candidates.append((0, fee, 1 + B.s, 0, B.P[j].tolist()))
        if way:
            setup = 1 + bits(B.n) if scan else sum(bool(w & M) for w in parts)
            ask = B.m * M.bit_count()
            for signal, A, D in way:
                for _, a, x, h, i, S in opt(A):
                    for _, b, y, k, j, T in opt(D):
                        candidates.append(
                            (
                                ask + a + b,
                                x + y,
                                setup + h + k,
                                max(i, j) + 1,
                                [signal, S, T],
                            )
                        )
        return prune(candidates)

    curve = opt(B.U)
    count = opt.cache_info().currsize
    opt.cache_clear()
    signals.cache_clear()
    return curve, count


def replay(B, mode, T):
    index = {tuple(v): i for i, v in enumerate(B.P.tolist())} if B.n < 8 else None

    def address(L):
        if index is not None:
            return index[tuple(L)]
        unused = list(range(B.n))
        c = 0
        for x in L:
            c += unused.index(x) * math.factorial(len(unused) - 1)
            unused.remove(x)
        return c

    orders = []
    depths = Counter()
    for i, E in enumerate(B.E):
        q = T
        k = 0
        while len(q) == 3 and type(q[1]) is list:
            v, A, D = q
            hit = v in E if mode == "scan" else v >> i & 1
            q = A if hit else D
            k += 1
        depths[k] += B.m
        orders.append(address(q))
    data = B.ledger(orders)
    return [sum(data), sum(j * k for j, k in depths.items()), max(depths), data]


def front(B, mode, force=False):
    L, N = plans(B, mode, force)
    _a, u, f, p, k, T = best(L)
    check = replay(B, mode, T)
    assert check[:3] == [f, u, k]
    return {
        "mode": mode,
        "work": N,
        "unit": [f + p + u, f, p, u, k],
        "ledger": check[-1],
        "rule": T,
        "envelope": [[str(x), s, f, z, k] for x, s, f, z, k, _ in L],
    }


def stable(B):
    import numpy as np

    # Move the two short rows to the end or the front, preserving the
    # order of each group. Count all adjacent transpositions.
    result = []
    for side in (0, 1):
        total = changes = 0
        for j, E in enumerate(B.E):
            order = sorted(range(B.n), key=lambda q: int(q in E) ^ side)
            swaps = sum(v > w for i, v in enumerate(order) for w in order[i + 1 :])
            changes += swaps * B.m
            idx = int(np.nonzero((B.P == order).all(axis=1))[0][0])
            total += int(B.by[j, idx])
        result.append([total, changes])
    return result
