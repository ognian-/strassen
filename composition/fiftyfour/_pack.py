"""Pooled order pricing with one or two physically missing second candidates."""

from collections import Counter
from functools import cache
from itertools import combinations, permutations
from math import factorial
from random import Random

import numpy as np

from ..fiftythree.shorter import one
from .common import past

SIZES = (2, 3, 5, 7, 9)
SEEDS = (54108, 54109)


@cache
def rows():
    H = [q for panel in past(41, "packing") for q in panel if q[0] >= 1000]
    assert len(H) == 456 and all(not q[6] and len(q[2]) == 2 for q in H)
    return tuple(tuple(tuple(z) for z in q[2]) for q in H)


def pools(n, seed=None, mode=None):
    G = [[i % len(rows()) for i in range(k, k + n)] for k in range(0, len(rows()), n)]
    if seed is not None:
        rng = Random(seed)
        if mode == "whole":
            rng.shuffle(G)
        elif mode == "common":
            order = list(range(n))
            rng.shuffle(order)
            G = [[x[j] for j in order] for x in G]
        else:
            assert mode == "inside"
            for g in G:
                rng.shuffle(g)
    return G


@cache
def orders(n):
    P = np.asarray(list(permutations(range(n))), dtype=np.int8)
    return P, np.argsort(P, axis=1).T.astype(np.int16, order="C")


def literal(g, loss, order, t):
    # Sorting, completed and partial inspections, fallback, successful service.
    H = rows()
    r = len(g) * t
    ledger = [0] * 5
    for j in order:
        L = H[g[j]]
        if j in loss:
            L = L[:1]
        setup = len(L) * (len(L) - 1).bit_length()
        if r <= setup:
            ledger[3] += t
            continue
        r -= setup
        ledger[0] += setup
        for a, b, out, fee in sorted(
            L, key=lambda row: (row[0].bit_count(), row[1].bit_length())
        ):
            if fee > r:
                ledger[2] += r
                r = 0
                ledger[3] += t
                break
            ledger[1] += fee
            r -= fee
            if out is not None:
                ledger[4] += min(t, t * out)
                break
        else:
            ledger[3] += t
    assert sum(ledger[:3]) + r == len(g) * t
    return tuple(ledger)


@cache
def pattern(n, t, g):
    return tuple(one(g, r, t) for r in range(n * t + 1))


@cache
def rates(n, t, default, exceptions):
    H = np.zeros([n] * len(exceptions), np.int16)
    for indices in permutations(range(n), len(exceptions)):
        v = [default] * n
        for j, q in zip(indices, exceptions):
            v[j] = q
        r = n * t
        fee = 0
        for a in v:
            r, z = a[r]
            fee += z
        H[indices] = fee
    return H


class Price:
    def __init__(self, n, t, G, count=2):
        self.n = n
        self.t = t
        self.G = G
        self.m = len(G)
        self.s = (factorial(n) - 1).bit_length()
        self.E = list(combinations(range(n), count))
        self.U = (1 << len(self.E)) - 1
        self.P, I = orders(n)
        self.rows = self.m * len(self.E)
        self.by = np.zeros((len(self.E), len(self.P)), np.int16)
        H = rows()
        ordinary = pattern(n, t, H[0])
        full = [pattern(n, t, g) for g in H]
        assert [j for j, R in enumerate(full) if R != ordinary] == [372]
        self.oracle = 0
        self.groups = 0
        for i, E in enumerate(self.E):
            bank = Counter(
                tuple(
                    (j, pattern(n, t, H[v][:1]) if j in E else full[v])
                    for j, v in enumerate(g)
                    if j in E or v == 372
                )
                for g in G
            )
            self.groups += len(bank)
            for B, q in bank.items():
                assert len(B) <= count + 1
                J, C = zip(*B)
                z = rates(n, t, ordinary, C)
                r = z[tuple(I[j] for j in J)]
                self.oracle += int(r.min()) * q
                self.by[i] += q * r
        self.price = {}
        self.shared = self.leaf(self.U)
        self.pair = sum(self.leaf(1 << j)[0] for j in range(len(self.E)))
        self.total = self.sum(self.U)
        assert self.oracle <= self.pair <= self.shared[0] <= self.rows * 2 * n * t

    def sum(self, M):
        return self.by[[i for i in range(len(self.E)) if M >> i & 1]].sum(
            axis=0, dtype=np.int32
        )

    def leaf(self, M):
        if M not in self.price:
            L = self.sum(M)
            j = int(L.argmin())
            self.price[M] = (int(L[j]), j, int((L == L[j]).sum()))
        return self.price[M]

    def ledger(self, choices):
        R = Counter()
        for E, j in zip(self.E, choices, strict=True):
            for g in self.G:
                R[literal(g, E, self.P[j].tolist(), self.t)] += 1
        bill = [sum(k * f[i] for f, k in R.items()) for i in range(5)]
        assert sum(bill) == sum(int(self.by[i, j]) for i, j in enumerate(choices))
        return bill

    def show(self, M):
        q, i, r = self.leaf(M)
        return [q, self.P[i].tolist(), r]

    def hits(self):
        return [
            sum(1 << j for j, E in enumerate(self.E) if i in E) for i in range(self.n)
        ]

    def gaps(self, cycle):
        assert len(self.E[0]) == 2
        Z = {}
        for i, (l, r) in enumerate(self.E):
            d = r - l
            g = min(d, self.n - d) if cycle else d
            Z[g] = Z.get(g, 0) | (1 << i)
        return Z
