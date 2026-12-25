"""Minimal infeasibility with a separate sum budget on two fee types."""

from collections import Counter
from itertools import combinations
from math import comb

from ..fiftythree.waivers import install as single
from ..fiftythree.waivers import profile
from .common import old


def make(n, k, t, e, delta=1):
    assert t >= 2 and delta >= 1
    h, r, d = profile(n, k, t + 1, e)
    if h <= k + 1:
        A, V = single(n, k, t, e)
        return A, [(i, (j,), b) for i, j, b in V]
    q = k - r
    assert h > k + 1 and d >= 3
    F = range(r, n)
    P = sorted(combinations(F, q), key=lambda S: sum(1 << j for j in S))
    m = delta + 2
    v = [[1] * (n - r) for _ in range(2)]
    if q == 1:
        v[0][0] += m
        v[1][1] += m
        for i in range(2, n - r if d == 3 else 3):
            v[0][i] += m - 1
            v[1][i] += m - 1
    else:
        U = set().union(*P[:3])
        assert len(U) == q + 1
        for i in set.intersection(*map(set, P[:3])):
            v[0][i - r] += m
            v[1][i - r] += m
        for S, (x, y) in zip(P[:3], ((0, m), (m, 0), (1, 1))):
            (i,) = U - set(S)
            v[0][i - r] += x
            v[1][i - r] += y
    large = (q + 1) * (m + 1)
    A = [[large] * r + T for T in v]
    a = r * large + q + m - 1 + int(q > 1) + max(0, q - 2) * m
    V = [(None, (0,), a), (None, (1,), a), (None, (0, 1), 2 * a - delta)]
    for j in range(3, d):
        S = P[j]
        if j < d - 1 or d == len(P):
            w = [2] * r + [1 + int(i in S) for i in F]
            b = 2 * k - 1
        else:
            c = 1 << (n - r)
            w = [c] * r + [1 << (i - r) for i in F]
            b = r * c + sum(w[i] for i in S) - 1
        V.append((None, (len(A),), b))
        A.append(w)
    if r and len(A) < t:
        V.extend((i, (len(A),), k) for i in range(r))
        A.append([1] * n)
    else:
        for i in range(r):
            j = 0 if e is None else i
            assert j < len(A)
            b = next(u for _, L, u in V if L == (j,))
            V.append((i, (j,), b + 1))
    return A, V


def certify(A, V, k, e=None):
    n = len(A[0])
    assert min(min(w) for w in A) > 0
    count = 0
    for j in range(len(A)):
        Z = [b for _, I, b in V if I == (j,)]
        if len(set(Z)) > 1:
            count += 1
            assert max(Z) == min(Z) + 1
            assert Z.count(min(Z) if e is None else max(Z)) == 1
    assert count <= (1 if e is None else e)
    W = [None] * len(V)
    total = 0
    for S in combinations(range(n), k):
        cost = [sum(w[i] for i in S) for w in A]
        bad = [
            j
            for j, (i, L, b) in enumerate(V)
            if i is not None and i not in S or sum(cost[t] for t in L) > b
        ]
        assert bad
        if len(bad) == 1:
            W[bad[0]] = S
        total += 1
    assert all(W) and len(set(W)) == len(V)
    return W, total


def small(top):
    if top == 4:
        k = 1
        A = [[4, 1, 3], [1, 4, 3]]
        caps = [3, 3]
        s = 5
    elif top == 3:
        k = 2
        A = [[3, 2, 1, 1], [1, 1, 3, 2], [1, 3, 2, 2], [2, 1, 1, 2]]
        caps = [4, 4, 4, 3]
        s = 7
    else:
        assert top == 2
        k = 3
        H = [{0, 1, 2, 6}, {3, 4, 5, 6}, {0, 3}, {0, 1, 3, 4}]
        for S in combinations(range(6), 3):
            T = set(S)
            if min(T) >= 3 or max(T) < 3 or H[2] <= T or T <= H[3]:
                continue
            H.append(T)
        A = [[1 + int(i in block) for i in range(7)] for block in H]
        caps = [5, 5, 4] + [5] * (len(A) - 3)
        s = 9
    V = [(None, (j,), b) for j, b in enumerate(caps)]
    V.append((None, (0, 1), s))
    W, _ = certify(A, V, k)
    n = len(A[0])
    t = len(A)
    assert profile(n, k, t, None)[0] == t
    assert profile(n, k, t + 1, None)[0] == t + 1
    return [top, n, k, t, A, V, W]


def two_strict(n, k, t):
    # Price both independently tightened clients, or a single client
    # holding both separate restrictions.
    assert n >= k + 2 and t >= 2
    A, V = make(n, k, t, None)
    C = [(i, L, b) for i, L, b in V if len(L) == 1]
    pool = []
    for S in combinations(range(n), k):
        z = [sum(A[j][i] for i in S) for j in range(2)]
        if all(i is None or i in S for i, _, _ in C) and all(
            sum(A[L[0]][i] for i in S) <= b for _, L, b in C
        ):
            pool.append((S, z))
    assert pool
    return [n, k, t, len(pool), pool[0]]


def same_sites():
    A, _ = make(5, 3, 2, None)
    assert [row[2:] for row in A] == [[4, 1, 3], [1, 4, 3]]
    logs = []
    for a, b, extra in ((2, 3, None), (3, 2, None), (3, 3, 5)):
        for separate in (False, True):
            W = [(None, (0,), 16 + a), (None, (1,), 16 + b)]
            if extra is not None:
                W.append((None, (0, 1), 32 + extra))
            W.extend(
                [
                    (0, (0,), 17 + a),
                    (1, (1,), 17 + b) if separate else (1, (0,), 17 + a),
                ]
            )
            private, _ = certify(A, W, 3, 2 if separate else None)
            logs.append([a, b, extra, separate, W, private])
    full = []
    for a in range(6):
        for b in range(6):
            pool = [i for i in range(2, 5) if A[0][i] <= a and A[1][i] <= b]
            full.append(
                [a, b, pool, min((A[0][j] + A[1][j] for j in pool), default=None)]
            )
    return A, logs, full


def run(times, inputs):
    assert old("waivers")["counts"]["strict"][:3] == [495, 3097, 98]
    summary = Counter()
    examples = []
    for n in range(1, 11):
        for k in range(1, n + 1):
            for t in (2, 3, 4, 5, 6, 8, 12, 16, 17):
                for name, e in zip(("strict", "none", "one", "all"), (None, 0, 1, t)):
                    for delta in (1, 3):
                        h, r, d = profile(n, k, t + 1, e)
                        H = profile(n, k, t, e)[0]
                        A, V = make(n, k, t, e, delta)
                        assert len(A) <= t and len(V) == h
                        W, c = certify(A, V, k, e)
                        assert c == comb(n, k)
                        summary[name, "cases"] += 1
                        summary[name, "subsets"] += c
                        assert 0 <= h - H <= 1
                        summary[name, "gain"] += h - H
                        if (
                            delta == 1
                            and h > H
                            and (n, k, t)
                            in ((3, 1, 2), (4, 2, 2), (8, 5, 6), (10, 5, 12))
                        ):
                            examples.append([[n, k, t, name], H, h, r, d, A, V, W])
    return {
        "fixed": same_sites(),
        "prices": [small(x) for x in (4, 3, 2)],
        "summary": [[list(k), v] for k, v in sorted(summary.items())],
        "examples": examples,
        "separate": [
            two_strict(*p) for p in ((3, 1, 2), (4, 2, 2), (8, 5, 6), (10, 5, 12))
        ],
    }
