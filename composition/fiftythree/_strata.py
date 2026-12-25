"""Time-local conservation of openings along price-preserving interval edits."""

from collections import defaultdict
from itertools import combinations

from ._cut import bits


def components(G, p, mode=2):
    # A vertex is a possible occupied (date,label) in a zero-excess path.
    if mode == 0:
        return {
            (i, x): 1 << (8 * p[x])
            for i, row in enumerate(G)
            for y in row
            for x in bits(y)
        }
    parent = {}

    def root(x):
        if x not in parent:
            parent[x] = x
        if parent[x] != x:
            parent[x] = root(parent[x])
        return parent[x]

    def join(x, y):
        a, b = root(x), root(y)
        parent[max(a, b)] = min(a, b)

    for i, row in enumerate(G):
        labels = set()
        for x, V in row.items():
            for j in bits(x):
                root((i, j))
                labels.add(j)
            for y in V:
                for j in bits(x & y):
                    join((i - 1, j), (i, j))
        if mode == 1:
            for a, b in combinations(sorted(labels), 2):
                if p[a] == p[b]:
                    join((i, a), (i, b))
        else:
            for x, y in combinations(row, 2):
                if (x ^ y).bit_count() == 2 and p[x & ~y] == p[y & ~x]:
                    join((i, x & ~y), (i, y & ~x))
    ids = {}
    sig = {}
    for x in sorted(parent):
        # Each component contains at most 5*49 openings.
        sig[x] = 1 << (8 * ids.setdefault(root(x), len(ids)))
    return sig


def strata(G, M):
    D = {0: {0: 1}}
    for i, row in enumerate(G):
        U = {}
        for y, Q in row.items():
            R = defaultdict(int)
            for x in Q:
                m = sum(M[i, j] for j in bits(y & ~x))
                for k, v in D[x].items():
                    R[k + m] += v
            U[y] = dict(R)
        D = U
    return D[0]


def marked(A, B, C, D):
    G = {(0, 0): {(0, 0): 1}}
    for l, (U, V) in enumerate(zip(A, B)):
        F = {}
        for x, S in U.items():
            for y, T in V.items():
                if y & ~x:
                    continue
                M = defaultdict(int)
                for i in S:
                    a = sum(C[l, v] for v in bits(x & ~i))
                    for j in T:
                        if (i, j) in G:
                            b = sum(D[l, v] for v in bits(y & ~j))
                            for (s, t), n in G[i, j].items():
                                M[s + a, t + b] += n
                if M:
                    F[x, y] = dict(M)
        G = F
    return G.get((0, 0), {})


def start(Z, C):
    return sum(
        C[i, j] for i, (x, y) in enumerate(zip(Z, [0] + Z)) for j in bits(x & ~y)
    )
