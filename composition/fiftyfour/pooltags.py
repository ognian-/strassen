"""Price the remaining private information in the two oracle gaps."""

from functools import cache
from itertools import combinations, product

import numpy as np

from ._pack import Price, orders, pattern, pools, rates, rows


def data(B):
    n, t, G = B.n, B.t, B.G
    H = rows()
    ordinary = pattern(n, t, H[0])
    _, I = orders(n)
    out = []
    private = []
    for i, E in enumerate(B.E):
        bank = {}
        for g in G:
            K = tuple(
                (j, pattern(n, t, H[v][:1]) if j in E else pattern(n, t, H[v]))
                for j, v in enumerate(g)
                if j in E or v == 372
            )
            bank.setdefault(K, []).append(G.index(g))
        oracle = 0
        F = []
        for K, A in bank.items():
            J, C = zip(*K)
            z = rates(n, t, ordinary, C)
            r = z[tuple(I[j] for j in J)]
            v = int(r.min())
            bit = int.from_bytes(
                np.packbits(r == v, bitorder="little").tobytes(), "little"
            )
            F.append((sum(1 << j for j in A), bit, v))
            oracle += len(A) * v
        u, _, _ = B.leaf(1 << i)
        if u > oracle:
            X = []
            for (A, R, _), (L, S, _) in combinations(F, 2):
                if not R & S:
                    X.append([A, L])
                    private.append([A, L, E])
            out.append((E, u - oracle, F, X))
    assert sum(x[1] for x in out) == B.pair - B.oracle
    return out, private


def satisfy(D, T):
    assignments = []
    for E, _, F, _ in D:
        O = None
        for A, Q, _ in F:
            if A & T:
                O = Q if O is None else Q & O
                if not O:
                    return None
        assignments.append((O & -O).bit_length() - 1)
    return assignments


def marker(B):
    D, pairs = data(B)
    names = [j for j, g in enumerate(B.G) if set(g) & {25, 372, 444}]
    full = (1 << B.m) - 1
    # Lower certificates for any partition, even if it breaks regular pools apart.
    edges = {}
    for A, L, E in pairs:
        for i, j in product(range(B.m), repeat=2):
            if (A >> i) & (L >> j) & 1:
                edges.setdefault(tuple(sorted([i, j])), E)
    triangles = [
        Q
        for Q in combinations(range(B.m), 3)
        if all(ij in edges for ij in combinations(Q, 2))
    ]
    sub = {0: None}
    for v in range(1, 1 << (len(names) + 1)):
        T = sum(1 << k for j, k in enumerate(names) if v >> j & 1)
        if v >> len(names):
            T |= full - sum(1 << k for k in names)
        sub[v] = satisfy(D, T)
    m = max(sub)

    @cache
    def solve(U):
        if not U:
            return 0, []
        return min(
            (1 + a, [k, *b])
            for k, z in sub.items()
            if z and k & U == k
            for a, b in [solve(U ^ k)]
        )

    q, L = solve(m)
    assert q == 2 + bool(triangles) and edges
    # Lower bound even if regular pools may be marked independently.
    conflicts = []
    for E, _, F, _ in D:
        minimal = []
        for k in range(2, len(F) + 1):
            for J in combinations(range(len(F)), k):
                if any(P <= set(J) for P in minimal):
                    continue
                W = [F[j][0] for j in J]
                T = sum(w & -w for w in W)
                if satisfy([(E, 0, F, ())], T) is None:
                    minimal.append(set(J))
                    conflicts.append([E, W, [(w & -w).bit_length() - 1 for w in W]])
    for r in range(1, len(names) + 1):
        exception = []
        for S in combinations(range(B.m), r):
            T = full - sum(1 << j for j in S)
            if all(any(not (w & T) for w in W) for _, W, _ in conflicts):
                assert satisfy(D, T)
                exception.append(S)
        if exception:
            break
    assert (
        min(
            sum(
                (k >> a) & 1
                for a in range(len(names))
                for k in L
                if not (k >> len(names))
            ),
            B.m,
        )
        == r
    )
    assert exception
    return {
        "n": B.n,
        "pairs": [[E, v, len(F), W] for E, v, F, W in D],
        "ids": names,
        "count": q,
        "masks": [[k, [B.P[z].tolist() for z in sub[k]]] for k in L],
        "disjoint_witness": [
            [i, j, edges[i, j]] for i, j in combinations(triangles[0], 2)
        ]
        if triangles
        else sorted(edges.items())[:1],
        "edges": len(edges),
        "minimum_exceptions": exception,
        "conflicts": conflicts,
    }


def run(times, inputs):
    return [marker(Price(n, 2, pools(n))) for n in (5, 9)]
