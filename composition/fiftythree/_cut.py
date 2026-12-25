"""Exact paths at all compiler cuts. Label prices are fixed through time."""

from functools import cache
from itertools import combinations
from random import Random

import numpy as np

from ..fiftytwo.calendar import model, old, past, plan
from ..thirtythree.compiler import replay


def source():
    rng = Random(52028)
    for j, d in old("spells")["controls"]:
        p = plan(past(45, "third")["cases"][j][1:])
        for cap in ("12", "13"):
            if cap not in d:
                continue
            ops, m, _, users = model(p, 0)
            order = d[cap][3]
            replay(p, order)
            slots = []
            for i in [*order, 0]:
                V = {b for b, r in users.items() if not b & m and r & (m | 1)}
                A = {b for b in V if not b & ops.get(i, 0)}
                n = max(0, len(V) - int(cap))
                slots.append((n, A))
                if i:
                    assert m >> i & 1 and not m & ops[i]
                    m ^= 1 << i
            assert not m
            fees = [dict.fromkeys(users, 1)]
            fees.extend(
                {b: rng.randint(1, 7) for b in sorted(users)} for _ in range(16)
            )
            yield j, int(cap), slots, fees


def bits(x):
    while x:
        yield x & -x
        x -= x & -x


def weight(price):
    @cache
    def cost(x):
        return sum(price[j] for j in bits(x))

    return cost


def check(S, l, price, X):
    assert len(X) == len(S)
    prev = 0
    z = 0
    for (n, A), g in zip(S, X):
        assert not g & ~sum(A) and g.bit_count() == max(0, n - l)
        z += sum(price[j] for j in bits(g & ~prev))
        prev = g
    return z


def table(S, l):
    states = []
    for n, A in S:
        M = [sum(T) for T in combinations(sorted(A), max(0, n - l))]
        states.append(M)
    return states


def preprocess(states):
    rows = []
    for M in states:
        # All subsets of each permitted mask, indexed independently at
        # each date. Costs on their intersection with a predecessor are
        # the only cross-date discounts.
        ids = {}
        tab = []
        for m in M:
            v = [0]
            for bit in bits(m):
                v.extend([x | bit for x in v])
            tab.append([ids.setdefault(x, len(ids)) for x in v])
        rows.append((np.array(tab, dtype=np.int32), ids))
    prev = [0]
    out = []
    for M, (T, Q) in zip(states, rows):
        # A predecessor contributes at every subset of its projection
        # onto this date's allowed set with enough space to be retained.
        L = sum(q for q in Q if q.bit_count() == 1)
        h = []
        p = []
        for j, m in enumerate(prev):
            v = [0]
            for bit in bits(m & L):
                v.extend([x | bit for x in v])
            for s in v:
                if s in Q:
                    h.append(Q[s])
                    p.append(j)
        out.append(
            (M, T, list(Q), np.array(h, dtype=np.int32), np.array(p, dtype=np.int32))
        )
        prev = M
    return out


def layers(data, price):
    W = weight(price)
    dyn = []
    z = np.zeros(1, dtype=np.int32)
    for M, T, Q, f, p in data:
        c = np.fromiter(map(W, Q), dtype=np.int32, count=len(Q))
        L = np.full(len(Q), 1000000, dtype=np.int32)
        np.minimum.at(L, f, z[p])
        L -= c
        V = L[T]
        z = V.min(axis=1) + c[T[:, -1]]
        dyn.append(z.tolist())
    need = {0: 0}
    assert data[-1][0] == [0]
    opt = dyn[-1][0]
    G = []
    for i in reversed(range(len(data))):
        data[i][0]
        if i:
            P, F = data[i - 1][0], dyn[i - 1]
        else:
            P, F = [0], [0]
        row = {}
        prev = {}
        for y, j in need.items():
            R = []
            for x, v in zip(P, F):
                w = j + W(y & ~x)
                if v + w == opt:
                    R.append(x)
                    if x not in prev or w < prev[x]:
                        prev[x] = w
            assert R
            row[y] = tuple(sorted(R))
        need = prev
        G.append(row)
    assert need == {0: opt}
    return opt, G[::-1]


def counts(D):
    cnt = {0: 1}
    for G in D:
        cnt = {x: sum(cnt[y] for y in F) for x, F in G.items()}
    return sum(cnt.values())


def summary(D):
    return [
        counts(D),
        max(map(len, D)),
        sum(map(len, D)),
        sum(len(v) for G in D for v in G.values()),
    ]
