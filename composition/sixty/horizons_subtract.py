"""Subtract a whole slot before taking each original partial-matrix price."""

from collections import Counter
from functools import lru_cache

import numpy as np

from ..fiftyfour import opposite
from ..fiftynine._pivotrows import rank
from ..fiftythree.eight import kernel
from . import horizons_meta as base


@lru_cache(maxsize=24)
def visible(t, leaves, k):
    o, j = divmod(k, 9)
    L, P, Q = opposite.maps()[j]
    perm = tuple(((i // 2 + 2 * (i % 2)) if o >= 4 else i) ^ (o % 4) for i in range(4))
    L = L[list(perm)]
    if o >= 4:
        L, P, Q = L.transpose(0, 2, 1), Q.T, P.T
    cols = np.zeros((16, len(L[0]), len(L[0])), int)
    for i in range(1, 16):
        b = i & -i
        cols[i] = cols[i ^ b] ^ L[b.bit_length() - 1]
    T = base.target(t, leaves)
    m = len(T)
    left = [np.eye(len(P.T), dtype=int)] * (m - len(leaves)) + [
        kernel(L[i ^ 1].T) for i in leaves
    ]
    right = [np.eye(len(Q), dtype=int)] * (m - len(leaves)) + [
        kernel(L[i ^ 2]) for i in leaves
    ]

    def obs(R, S):
        F = kernel(S)
        return [kernel(F @ r.T) @ r % 2 for r in R]

    def rep(M):
        return tuple(sum(int(x) << i for i, x in enumerate(r)) for r in M)

    A, B = obs(left, P), obs(right, Q.T)

    def table(X, Y):
        G = []
        for i, R in enumerate(X):
            G.extend(
                rep(np.hstack([(R @ cols[T[i][j]] @ q.T) % 2 for j, q in enumerate(Y)]))
            )

        @lru_cache(None)
        def blocks(s):
            mats = [[rep((r @ cols[s] @ q.T) % 2) for q in Y] for r in X]
            active = {}

            @lru_cache(maxsize=32)
            def col(v):
                h = []
                for rr in mats:
                    x = 0
                    g = [0] * len(rr[0])
                    for j, q in enumerate(Y):
                        if v >> j & 1:
                            g = [a | (b << x) for a, b in zip(g, rr[j], strict=True)]
                        x += len(q)
                    h.extend(g)
                return h

            def modified(u, v):
                if u not in active:
                    active[u] = tuple(
                        z for j, r in enumerate(X) for z in [bool(u >> j & 1)] * len(r)
                    )
                return rank(
                    (
                        a ^ b if f else a
                        for a, b, f in zip(G, col(v), active[u], strict=True)
                    )
                )

            return modified

        return rank(G), blocks

    tables = [table(A, right), table(left, B), table(A, B)]
    price = tables[0][0] + tables[1][0] - tables[2][0]

    def cost(s):
        return (
            rank(rep(P @ cols[s] % 2))
            + rank(rep(cols[s] @ Q % 2))
            - rank(rep(P @ cols[s] @ Q % 2))
        )

    tariffs = [0] + [cost(s) for s in range(1, 16)]

    @lru_cache(maxsize=8192)
    def test(s, u, v):
        goal = price - tariffs[s]
        a = tables[0][1](s)(u, v)
        if a > goal:
            return False
        b = tables[1][1](s)(u, v)
        if b > goal:
            return False
        return a + b - tables[2][1](s)(u, v) == goal

    return price, tariffs, test


def scan(t, leaves, z, slots, limit=5000):
    probes = [
        k
        for k in base.old(58, "horizons")["pivots"][str(t)]["probes"]
        if k % 9 in (3, 4, 5)
    ]
    tests = []
    for p in probes:
        c, v, f = visible(t, leaves, p)
        assert c == sum(x * y for x, y in zip(z, v[1:], strict=True)), (
            t,
            leaves,
            z,
            p,
            c,
            v,
        )
        tests.append(f)
    result = []
    for s, D in sorted(slots, key=lambda item: sum(m.bit_count() for _, m in item[1])):
        arrivals = sum(m.bit_count() for _, m in D)
        rejects = Counter()
        winner = None
        count = 0
        for u, w in D:
            while w:
                bit = w & -w
                w ^= bit
                v = bit.bit_length() - 1
                count += 1
                for p, f in zip(probes, tests, strict=True):
                    if not f(s, u, v):
                        rejects[p] += 1
                        break
                else:
                    winner = (u, v)
                    break
                if count >= limit:
                    break
            if winner or count >= limit:
                break
        result.append([s, arrivals, sorted(rejects.items()), winner])
        if not winner and count == arrivals:
            return s, result
    return None, result


def run():
    data = []
    for t, p in [(0, 2), (3, 1)]:
        solvers = {}
        for leaves, z in base.allocation(t, p):
            g, h = base.slack(t, leaves, z)
            if min((*g.values(), *h.values())) < 0:
                continue
            if leaves not in solvers:
                solvers[leaves] = base.tests(t, leaves)
            gate = solvers[leaves]
            if "fail" in gate(z, g, h):
                continue
            w = gate(z, g, h, gather=True)
            data.append([t, leaves, z, *scan(t, leaves, z, w["candidates"], 2000)])
    return data
