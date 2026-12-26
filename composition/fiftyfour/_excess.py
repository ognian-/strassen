"""Reachability by serial edits among bounded-cost paths of a signed program."""

from collections import defaultdict
from functools import cache

import numpy as np

from ..fiftythree._circles import by_edge, edgeparity
from ..fiftythree._classes import split
from ..fiftythree._cut import check, weight
from ..fiftythree._swaps import Language


def closed(G, base):
    """Regenerate the single-swap components. Check sizes and the split bit."""
    M = edgeparity(G)[2]
    H = by_edge(G, M)
    W = []

    def saturate(n, X):
        L = Language(G, X)
        while not L.closed:
            L.advance()
        if n == L.sizes[L.front[-1]]:
            W.append(L)
            return True
        assert n > L.sizes[L.front[-1]]
        return False

    for s, (n, X) in H.items():
        if not saturate(n, X):
            assert n == 216
            for b, Y in split(G, M, s, n):
                assert saturate(b, Y)
                L = W[-1]
                rest = {L.front[-1]}
                for _ in range(24):
                    rest = {v for a in rest for x, v in L.nodes[a]}
                assert {bool(x & (1 << 23)) for a in rest for x, v in L.nodes[a]} == {
                    b == 180
                }
    assert [L.sizes[L.front[-1]] for L in W] == base["sizes"]
    return W


def corridor(data, price, h):
    W = weight(price)
    dyn = []
    z = np.zeros(1, dtype=np.int32)
    for M, T, Q, f, p in data:
        c = np.fromiter(map(W, Q), dtype=np.int32, count=len(Q))
        L = np.full(len(Q), 1000000, dtype=np.int32)
        np.minimum.at(L, f, z[p])
        L -= c
        z = L[T].min(axis=1) + c[T[:, -1]]
        dyn.append(z.tolist())
    aim = dyn[-1][0] + h
    need = {0: 0}
    G = []
    for i in reversed(range(len(data))):
        P, F = (data[i - 1][0], dyn[i - 1]) if i else ([0], [0])
        row = defaultdict(list)
        prev = {}
        for y, j in need.items():
            for x, v in zip(P, F):
                w = W(y & ~x)
                e = v + w + j
                if e <= aim:
                    prev[x] = min(prev.get(x, aim + 1), w + j)
                    row[x].append((y, w))
        G.append((dict(row), need))
        need = prev
    assert need == {0: aim - h}
    return aim, G[::-1]


class Near(Language):
    def __init__(self, N):
        self.index = {}
        self.nodes = [(), ()]
        self.sizes = [0, 1]
        aim, G = N

        @cache
        def build(i, x, z):
            if i == len(G):
                return 1
            F, D = G[i]
            return self.record(
                tuple(
                    (y, build(i + 1, y, z - w))
                    for y, w in sorted(F[x])
                    if D[y] + w <= z
                )
            )

        self.total = build(0, 0, aim)
        build.cache_clear()
        self.opts = {}

    def conv(self, L):
        @cache
        def add(w):
            if w <= 1:
                return w
            return self.record(tuple((x, add(v)) for x, v in L.nodes[w]))

        a = add(L.front[-1])
        add.cache_clear()
        return a

    def image(self, src):
        @cache
        def union(V):
            if len(V) == 1:
                return next(iter(V))
            G = defaultdict(set)
            for u in V:
                for x, v in self.nodes[u]:
                    G[x].add(v)
            return self.record(
                tuple((x, union(frozenset(F))) for x, F in sorted(G.items()))
            )

        @cache
        def walk(w, z, a, b):
            if w <= 1:
                return w
            if w == z:
                return w
            F = defaultdict(set)
            if not a:
                for x, u in self.nodes[w]:
                    for y, k in self.nodes[z]:
                        if x == y:
                            v = walk(u, k, 0, 0)
                        elif (x ^ y).bit_count() == 2:
                            v = walk(u, k, x & ~y, y & ~x)
                        else:
                            continue
                        if v:
                            F[y].add(v)
            else:
                if z not in self.opts:
                    self.opts[z] = dict(self.nodes[z])
                U = self.opts[z]
                for x, u in self.nodes[w]:
                    if x in U and (v := walk(u, U[x], -1, -1)):
                        F[x].add(v)
                    if (
                        a > 0
                        and x & a
                        and not x & b
                        and (y := (x ^ a ^ b)) in U
                        and (v := walk(u, U[y], a, b))
                    ):
                        F[y].add(v)
            return self.record(
                tuple((y, union(frozenset(V))) for y, V in sorted(F.items()))
            )

        a = walk(src, self.total, 0, 0)
        union.cache_clear()
        walk.cache_clear()
        return a

    # A canonical common witness. Both languages are held by this machine.

    def shared(self, w, q):
        @cache
        def inside(u, v):
            if u <= 1:
                return () if u else None
            if v not in self.opts:
                self.opts[v] = dict(self.nodes[v])
            U = self.opts[v]
            for x, a in self.nodes[u]:
                if x in U and (r := inside(a, U[x])) is not None:
                    return (x, *r)
            return None

        a = inside(q, w)
        inside.cache_clear()
        return a


def replay(S, l, p, bill, X, ops):
    X = list(X)
    ledger = [check(S, l, p, X) - bill]
    for i, j, x, y in ops:
        assert 0 <= i <= j < len(X) and x.bit_count() == 1 and y.bit_count() == 1
        for t in range(i, j + 1):
            assert x & X[t] and not y & X[t]
            X[t] ^= x | y
        ledger.append(check(S, l, p, X) - bill)
    assert min(ledger) >= 0
    return X, ledger


def connect(M, W, S, l, p, bill, h):
    Q = [M.conv(w) for w in W]
    left = set(range(len(Q)))
    results = []
    labels = [None] * len(Q)
    while left:
        i = min(left)
        seen = {i}
        M.front = [Q[i]]
        routes = []
        while seen != left:
            u = M.image(M.front[-1])
            if u == M.front[-1]:
                break
            M.front.append(u)
            for j in sorted(left - seen):
                end = M.shared(u, Q[j])
                if end is None:
                    continue
                ops = M.trail(len(M.front) - 1, end)
                X = list(end)
                for a, b, x, y in reversed(ops):
                    for t in range(a, b + 1):
                        X[t] ^= x | y
                Y, bills = replay(S, l, p, bill, X, ops)
                assert (
                    Y == list(end)
                    and not bills[0]
                    and not bills[-1]
                    and max(bills) <= h
                )
                from ..fiftythree._classes import accepts

                assert accepts(W[i], X) and accepts(W[j], Y)
                routes.append([j, X, ops, bills])
                seen.add(j)
        results.append(
            {
                "start": i,
                "reach": [M.sizes[w] for w in M.front],
                "joined": routes,
                "fixed": seen != left,
            }
        )
        for j in seen:
            labels[j] = i
        left -= seen
    return {"size": M.sizes[M.total], "groups": labels, "searches": results}
