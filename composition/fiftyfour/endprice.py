"""The reserve to target every cheapest endpoint on the strict-loss example."""

from collections import defaultdict
from functools import cache
from multiprocessing import Pool

from ..fiftythree._cut import preprocess, source, table
from ..fortyseven.common import get
from ._excess import Near, corridor


def components(M):
    N = M.nodes
    tab = {}

    def opt(a):
        if a not in tab:
            tab[a] = dict(N[a])
        return tab[a]

    @cache
    def union(V):
        if len(V) == 1:
            return next(iter(V))
        G = defaultdict(set)
        for u in V:
            for x, v in N[u]:
                G[x].add(v)
        return M.record(tuple((x, union(frozenset(F))) for x, F in sorted(G.items())))

    @cache
    def common(a, b):
        if a == b:
            return True
        if len(N[b]) < len(N[a]):
            a, b = b, a
        T = opt(b)
        return any(x in T and common(u, T[x]) for x, u in N[a])

    @cache
    def bridge(a, b, x, y):
        if common(a, b):
            return True
        T = opt(b)
        return any(
            t & x and not t & y and (q := t ^ x ^ y) in T and bridge(u, T[q], x, y)
            for t, u in N[a]
        )

    @cache
    def by(z):
        if z == 1:
            return (1,)
        cells = defaultdict(list)
        A = []
        for x, u in N[z]:
            for w in by(u):
                cells[x].append(len(A))
                A.append((x, w))
        F = list(range(len(A)))

        def key(i):
            while F[i] != i:
                F[i] = F[F[i]]
                i = F[i]
            return i

        for x, P in cells.items():
            for y, Q in cells.items():
                if x >= y or (x ^ y).bit_count() != 2:
                    continue
                for i in P:
                    for j in Q:
                        if key(i) != key(j) and bridge(
                            A[i][1], A[j][1], x & ~y, y & ~x
                        ):
                            F[key(i)] = key(j)
        D = defaultdict(lambda: defaultdict(set))
        for i, (x, w) in enumerate(A):
            D[key(i)][x].add(w)
        if len(D) == 1:
            return (z,)
        return tuple(
            M.record(tuple((x, union(frozenset(V))) for x, V in R.items()))
            for R in D.values()
        )

    ans = by(M.total)
    assert sum(M.sizes[x] for x in ans) == M.sizes[M.total]
    for fn in (by, union, common, bridge):
        fn.cache_clear()
    return ans


def classify(M, P, B, l):
    W = components(M)

    @cache
    def pairs(a, b, r):
        if a == 1:
            return 1
        D = dict(P.nodes[r])
        return sum(
            pairs(u, v, D[x])
            for x, u in M.nodes[a]
            if x in D
            for y, v in B.nodes[b]
            if not ((x & ~y) if l else (y & ~x))
        )

    Z = M.conv(P)
    rows = sorted(
        [
            [M.sizes[q], int(M.shared(q, Z) is not None), pairs(q, B.total, P.total)]
            for q in W
        ],
        reverse=True,
    )
    pairs.cache_clear()
    return rows


def work(args):
    l, prev = args
    S, P = next(source())[2:]
    p = P[9]
    data = preprocess(table(S, l))
    B = Near(corridor(preprocess(table(S, 1 - l)), p, 0))
    C = Near(corridor(data, p, 1))
    R = Near(corridor(data, p, 0))
    R.front = [R.total]
    C.front = [C.conv(R)]
    n = prev["nested"]
    rows = []
    for h in range(1, 7):
        M = Near(corridor(data, p, h))
        record = classify(M, C, B, l)
        assert sum(c for a, b, c in record) == n
        [(size, m)] = [(a, c) for a, b, c in record if b]
        if h == 1:
            assert [size, m] == prev["spheres"][-1]
        rows.append([M.sizes[M.total], m, record])
        if m == n:
            break
    assert rows[-1][1] == n
    return rows


def run(times, inputs):
    with Pool(2) as Q:
        return Q.map(work, list(enumerate(get("paidends", inputs))))
