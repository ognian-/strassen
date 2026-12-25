"""Minimum lists of named Hall cuts on a line and geometric alternatives."""

from collections import Counter
from itertools import combinations, permutations, product
from math import comb


def labels(P, slack):
    """Fixed left order, prescribed right ranks (ties allowed)."""
    return [
        (i, j)
        for i in range(len(P))
        for j in range(i, len(P))
        if P[i] <= P[j]
        and (i < j or any(P[h] < P[i] for h in range(i + 1, len(P))))
        and (slack or not i or P[j] == len(P) - 1 or max(P[:i]) > P[j])
    ]


def witness(P, i, j, slack):
    n = len(P)
    S = {h for h, z in enumerate(P) if h >= i and z <= P[j]}
    x = sum(h < i and z <= P[j] for h, z in enumerate(P))
    l = x + int(x > 0)
    r = l + len(S) - 2
    R = [
        (0 if h < i else l, r if z <= P[j] else n + slack - 1) for h, z in enumerate(P)
    ]
    assert all(
        R[a][0] <= R[b][0] and (P[a] < P[b] or R[a][1] >= R[b][1])
        for a, b in combinations(range(n), 2)
    )
    assert all(R[a][1] <= R[b][1] for a, b in permutations(range(n), 2) if P[a] < P[b])
    return R, sum(1 << h for h in S)


def deficits(F):
    V = [((2 << b) - 1) ^ ((1 << a) - 1) for a, b in F]
    U = [0]
    for v in V:
        U += [a | v for a in U]
    return [s for s, m in enumerate(U) if s.bit_count() > m.bit_count()]


def check(F, m):
    # Independent check on intervals. Earliest deadline among available roles.
    L = list(range(len(F)))
    for i in range(m):
        j = min((a for a in L if F[a][0] <= i), key=lambda a: F[a][1], default=None)
        if j is not None:
            if F[j][1] < i:
                return False
            L.remove(j)
    return not L


def small(n, m):
    pairs = [(i, j) for i in range(m) for j in range(i, m)]
    stat = Counter()
    for F in product(pairs, repeat=n):
        Z = deficits(F)
        assert bool(Z) != check(F, m)
        g = sorted(range(n), key=lambda i: (F[i][0], i))
        h = sorted(range(n), key=lambda i: (F[i][1], i))
        p = [h.index(i) for i in g]
        ans = any(
            sum(1 << g[a] for a in range(i, n) if p[a] <= p[j]) in Z
            for i, j in labels(p, m > n)
        )
        assert ans == bool(Z), (F, g, h, p, Z, labels(p, m > n))
        stat[bool(Z), len(Z) == 1] += 1
    return [n, m, sorted(stat.items())]


def run(times, inputs):
    hist = []
    for n in range(2, 9):
        counts = Counter()
        for P in permutations(range(n)):
            H = labels(P, False)
            counts[len(H)] += 1
            if n <= 6:
                for s in (0, 1):
                    for i, j in labels(P, s):
                        F, k = witness(P, i, j, s)
                        assert deficits(F) == [k]
        assert max(counts) == comb(n, 2) - max(n - 3, 0)
        assert len(labels(range(n), 0)) == 2 * n - 3
        hist.append([n, counts])
    fixed = []
    for k in range(2, 8):
        F = []
        for S in combinations(range(2 * k), k + 1):
            T = [(0, k - 1) if i in S else (k, 2 * k - 1) for i in range(2 * k)]
            assert deficits(T) == [sum(1 << i for i in S)]
            F.append(S)
        fixed.append([k, len(F)])
    return {
        "orders": hist,
        "halves": fixed,
        "all": [small(n, m) for n in (3, 4) for m in (n, n + 1)],
    }
