"""Connectivity of optimal schedules and exact counts of repairable starts."""

from collections import defaultdict

from ._batch import Batch
from ._circles import by_edge, edgeparity
from ._swaps import Language


def accepts(L, X):
    u = L.front[-1]
    for x in X:
        u = dict(L.nodes[u]).get(x)
        if u is None:
            return False
    return u == 1


def split(G, M, s, left):
    # The only strict fibre of the edge parity test on the 128 graphs.
    assert left == 216
    # Extra digit here is conditional. The same test does not have to
    # remain unchanged on a different coset.
    D = {0: {(0, False): (1, ())}}
    for i, (row, U) in enumerate(zip(G, M)):
        V = {}
        for y, Q in row.items():
            R = {}
            for x in Q:
                for (r, t), (n, p) in D[x].items():
                    k = (r ^ U[x, y], t or (i == 24 and bool(y & 1 << 23)))
                    if k in R:
                        R[k] = (R[k][0] + n, R[k][1])
                    else:
                        R[k] = (n, (*p, y))
            V[y] = R
        D = V
    Z = [D[0][s, b] for b in (True, False)]
    assert [z for z, _ in Z] == [180, 36]
    return Z


def classes(G, crosscheck=False):
    v, r, M = edgeparity(G)
    H = by_edge(G, M)
    single = []
    parity = []
    radius = []
    words = []

    def close(X):
        L = Language(G, X)
        while not L.closed:
            L.advance()
        return L

    for s, (n, X) in H.items():
        L = close(X)
        k = L.sizes[L.front[-1]]
        if k == n:
            words.append(L)
            single.append((k, X))
            parity.append(s)
            radius.append(len(L.front) - 1)
        else:
            assert k < n
            pair = split(G, M, s, n)
            for m, Y in pair:
                L = close(Y)
                assert L.sizes[L.front[-1]] == m
                assert sum(accepts(L, K) for _, K in pair) == 1
                here = {L.front[-1]}
                for _ in range(24):
                    here = {v for a in here for x, v in L.nodes[a]}
                assert {bool(x & 1 << 23) for a in here for x, v in L.nodes[a]} == {
                    m == 180
                }
                words.append(L)
                single.append((m, Y))
                parity.append(s)
                radius.append(len(L.front) - 1)
    sizes = [k for k, x in single]
    groups = [list(range(len(single)))]
    for width in range(2, 7):
        if not any(groups[-1]):
            break
        remaining = set(range(len(single)))
        row = [None] * len(single)
        while remaining:
            i = min(remaining)
            L = Batch(G, single[i][1], width)
            while not L.closed:
                L.advance()
            numbers = [j for j in sorted(remaining) if accepts(L, single[j][1])]
            assert (
                i in numbers and sum(sizes[j] for j in numbers) == L.sizes[L.front[-1]]
            )
            for j in numbers:
                row[j] = i
            remaining.difference_update(numbers)
        groups.append(row)
    costs = []
    if crosscheck:
        for i, A in enumerate(words):
            for j, B in enumerate(words[:i]):
                k, X, Y = contact(A, B)
                costs.append([j, i, k])
        for h, row in enumerate(groups, 1):
            t = groups[0][:]
            for u, w, k in sorted(costs, key=lambda q: q[2]):
                if k <= h:
                    x, y = sorted((t[u], t[w]))
                    t = [x if j == y else j for j in t]
            assert t == row
    return (
        {
            "distances": costs,
            "pairs": v,
            "rank": r,
            "sizes": sizes,
            "radius": radius,
            "groups": groups,
            "cosets": len(H),
        },
        M,
        {s: j for j, s in enumerate(parity)},
    )


def paired(A, B, C, D):
    # Only needed for graphs admitting some nested pair. They all have
    # complete edge parity classes without a supplemental bit.
    U, M, S = C
    V, N, T = D
    assert len(S) == len(U["sizes"]) and len(T) == len(V["sizes"])
    G = {(0, 0): {(0, 0): 1}}
    for X, Y, P, Q in zip(A, B, M, N):
        F = {}
        for x, R in X.items():
            for y, L in Y.items():
                if y & ~x:
                    continue
                W = defaultdict(int)
                for i in R:
                    for j in L:
                        if (i, j) in G:
                            for (a, b), m in G[i, j].items():
                                W[a ^ P[i, x], b ^ Q[j, y]] += m
                if W:
                    F[x, y] = dict(W)
        G = F
    return sorted((S[x], T[y], m) for (x, y), m in G[0, 0].items())


def reachable(C, D, H):
    def group(C, i):
        return C["groups"][min(i, len(C["groups"]) - 1)]

    out = []
    for i in range(max(len(C["groups"]), len(D["groups"]))):
        a, b = group(C, i), group(D, i)
        K = {(a[s], b[t]) for s, t, m in H}
        out.append(
            sum(
                c * d
                for j, c in enumerate(C["sizes"])
                for l, d in enumerate(D["sizes"])
                if (a[j], b[l]) in K
            )
        )
    return out


def contact(A, B):
    from functools import cache

    from ._batch import matching

    options = cache(matching)

    @cache
    def best(a, b, s):
        if a == 1:
            return 0
        z = 10000
        for x, u in A.nodes[a]:
            for y, v in B.nodes[b]:
                if (x ^ y).bit_count() >= 2 * (z + len(s)):
                    continue
                for t in options(x, y):
                    h = len(t - s)
                    if h < z:
                        z = min(z, h + best(u, v, t))
                        if not z:
                            return 0
        return z

    a, b = A.front[-1], B.front[-1]
    d = best(a, b, frozenset())
    assert d >= 2
    P = []
    Q = []
    s = frozenset()
    while a != 1:
        x, u, y, v, t = next(
            (x, u, y, v, t)
            for x, u in A.nodes[a]
            for y, v in B.nodes[b]
            for t in options(x, y)
            if len(t - s) + best(u, v, t) == best(a, b, s)
        )
        P.append(x)
        Q.append(y)
        a, b, s = u, v, t
    best.cache_clear()
    options.cache_clear()
    return d, P, Q
