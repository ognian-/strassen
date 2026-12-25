"""Independent finite checks for the correction-price inequalities."""

from collections import Counter
from itertools import combinations, product

import numpy as np

from .pencils import solve

# A singleton code for one input block records the two input legs.
# Demand j needs the two codes (j,c,c), c=0,1. Count exact deletions
# inside the four ordinary products and distinguish a misplaced edge.


def lower(t, mask):
    g = mask.bit_count()
    if g > t:
        return []
    if t >= 5:
        return [2 * t - 7]
    bill = []
    for defects in product(range(5), repeat=t - g):
        # Code 4 denotes every code that does not supply a demanded position.
        r = Counter([i for i in range(4) if mask >> i & 1] + list(defects))
        seen = [i for i in (0, 2) if r[i] and r[i + 1]]
        miss = any(r[j] == 1 and not mask >> j & 1 for i in seen for j in (i, i + 1))
        bill.append(max(0, 2 * (t - len(seen)) - 3) + miss)
    return bill


def transpose(mask):
    return sum(((mask >> j) & 1) << (j // 2 + 2 * (j % 2)) for j in range(4))


def blocks():
    from functools import cache

    @cache
    def score(i, m):
        return min(lower(i, m))

    costs = {}
    for i, j in product(range(10), repeat=2):
        Q = []
        for m in range(16):
            if m.bit_count() > min(i, j):
                continue
            u, v = score(i, m), score(j, transpose(m))
            loss = 3 * (u + v) + 2 - i - j
            assert loss >= 0
            assert loss > 0 or ((i, j) == (1, 1) or i == j == 4 and m == 15)
            Q.append([loss, m, u, v])
        costs[i, j] = min(Q)
    return [[i, j, *v] for (i, j), v in costs.items()]


def derangements():
    # Project to two disjoint row combinations. Exhaust both independent
    # 4 by 4 arrays, through and including the first successful weight.
    result = []
    examples = []
    for p in [(2, 3, 0, 1), (1, 2, 3, 0)]:
        table = []
        for n in range(5):
            H = Counter()
            for q in combinations(range(32), n):
                X = [(1 << j) | (16 << u) for j, u in enumerate(p)]
                for i in q:
                    X[i // 4 % 4] ^= 1 << (i % 4 + 4 * (i // 16))
                k, t = solve(X, 3)
                if k is not None:
                    if not H:
                        examples.append([p, q, k])
                    H[t] += 1
            table.append(sorted(H.items()))
            if H:
                break
        result.append(table)
    return result, examples


def wedge(x):
    a, b, c = x % 2, x >> 1 & 1, x >> 2 & 1
    return np.array([[0, c, b], [c, 0, a], [b, a, 0]], dtype=int)


def rank(A):
    D = {}
    for row in A:
        k = sum(int(x & 1) << j for j, x in enumerate(row))
        while k:
            i = k & -k
            if i not in D:
                D[i] = k
                break
            k ^= D[i]
    return len(D)


def projected(z):
    # Eliminate a direction of invertible 2 by 2 matrix shape.
    k = z.bit_length() - 1
    P = [0] * 4
    for i, j in enumerate(v for v in range(4) if v != k):
        P[j] = 1 << i
        if z >> j & 1:
            P[k] ^= 1 << i
    return list(map(wedge, P))


def cycle(P, L):
    n = len(L)
    G = np.kron(np.eye(n, dtype=int), np.block([[P[0], P[1]], [P[2], P[3]]]))
    for k, (i, j, s) in enumerate(L):
        a = 6 * ((k + 1) % n) + 3 * i
        b = 6 * k + 3 * j
        G[a : a + 3, b : b + 3] ^= P[s]
    return rank(G)


def short_cycles():
    shapes = list(map(projected, (6, 7, 9, 11, 13, 14)))
    assert all(rank(np.block([[P[0], P[1]], [P[2], P[3]]])) == 6 for P in shapes)
    out = []
    for n in (1, 2):
        H = Counter()
        for L in product(product(range(2), range(2), range(4)), repeat=n):
            h = max(cycle(P, L) for P in shapes)
            assert h >= 5 * n
            assert (h == 5 * n) == (n == 1 and L[0][2] == 2 * L[0][0] + L[0][1])
            H[h] += 1
        out.append(sorted(H.items()))
    return out


def mixed(x):
    # Map (v0,v1) -> x0 tensor v1 - v0 tensor x1.
    U = x[:2].reshape(2, 1)
    V = x[2:].reshape(2, 1)
    I = np.eye(2, dtype=int)
    return np.concatenate((-np.kron(I, V), np.kron(U, I)), axis=1)


def exterior():
    h = Counter()
    for x in product(range(2), repeat=4):
        A = mixed(np.array(x))
        h[rank(A)] += 1
        assert list(A @ np.array(x)) == [0] * 4
    assert max(h) == 3
    K = list(map(mixed, np.eye(4, dtype=int)))
    G = np.block([[K[0], K[1]], [K[2], K[3]]])
    assert rank(G) == 8
    for i in range(4):
        # Keep the two columns complementary to the kernel of K[i]
        # and the rows complementary to the image of K[i xor 1].
        b = list(range(2, 4)) if i < 2 else [0, 1]
        a = [j for j in range(4) if not any(K[i ^ 1][j])]
        assert len(a) == 2 and not K[i ^ 2][:, b].any()
        assert rank(K[i][a, :][:, b]) == 2
    return sorted(h.items())


def standard():
    return np.array(
        [
            [[1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1]],
            [[0, 0, 1, 1], [1, 0, 0, 0], [0, 0, 1, -1]],
            [[1, 0, 0, 0], [0, 1, 0, -1], [0, 1, 0, 1]],
            [[0, 0, 0, 1], [-1, 0, 1, 0], [1, 0, 1, 0]],
            [[1, 1, 0, 0], [0, 0, 0, 1], [-1, 1, 0, 0]],
            [[-1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1]],
            [[0, 1, 0, -1], [0, 0, 1, 1], [1, 0, 0, 0]],
        ]
    ).reshape(-1, 3, 2, 2)


def evaluation(F):
    return sum(
        np.einsum("i,j,k->ijk", x.flatten(), y.flatten(), z.flatten()) for x, y, z in F
    )


def target(m):
    T = np.zeros((4, 2 * m, 2 * m), dtype=int)
    for i, c, j in product(range(2), range(2), range(m)):
        T[2 * i + c, m * c + j, m * i + j] = 1
    return T


def orbit():
    W = standard()
    G = [
        np.array([[a, b], [c, d]])
        for a, b, c, d in product([0, 1], repeat=4)
        if abs(a * d - b * c) == 1
    ]

    def inv(u):
        a, b, c, d = u.flatten()
        return (a * d - b * c) * np.array([[d, -b], [-c, a]])

    H = Counter()
    signed = None
    for S, T, R in product(G, repeat=3):
        U = np.stack(
            (S.T @ W[:, 0] @ inv(T).T, T.T @ W[:, 1] @ inv(R).T, inv(S) @ W[:, 2] @ R),
            axis=1,
        ).reshape(7, 3, 4)
        assert np.array_equal(evaluation(U), target(2))
        hit = np.count_nonzero(U % 2, axis=(1, 2)) == 3
        H[int(hit.sum())] += 1
        if hit.sum() == 1 and abs(U).max() <= 1 and signed is None:
            v = evaluation(U[hit])
            if np.count_nonzero(v) == int(v.sum()) == int((v * target(2)).sum()) == 1:
                signed = U[~hit].tolist()
    assert signed and max(H) == 1
    return sorted(H.items()), signed


def constructions():
    freq, X = orbit()
    controls = []
    for m in range(1, 10):
        E = np.eye(2 * m, dtype=int)
        A = np.eye(4, dtype=int)
        a = m // 3
        F = []
        for h in range(a):
            k = [3 * h, 3 * h + 1, m + 3 * h, m + 3 * h + 1]
            for t, u, v in X:
                F.append([np.array(t), np.array(u) @ E[k, :], np.array(v) @ E[k, :]])
        for j in range(3 * a, m):
            for i in range(2):
                F.append([A[3 * i], E[i * m + j], E[i * m + j]])
        assert len(F) == 2 * m
        d = target(m) - evaluation(F)
        assert d.min() == 0 and d.max() == 1
        # A separate construction preserves both outer dimensions.
        P = [
            (A[2 * i + (i ^ (j % 2))], E[(i ^ (j % 2)) * m + j], E[i * m + j])
            for i in range(2)
            for j in range(m)
        ]
        v = target(m) - evaluation(P)
        assert np.count_nonzero(v) == 2 * m
        assert all(rank(np.array(g)) == 2 * m for g in list(zip(*P, strict=True))[1:])
        assert np.count_nonzero(d) == (5 * m + 2) // 3
        controls.append([m, 8 * m // 5 + 1, int(d.sum()), int(v.sum())])
    return freq, X, controls


def run(times, inputs):
    z = blocks()
    return {
        "blocks": z,
        "swap": derangements(),
        "cycles": short_cycles(),
        "wedge": exterior(),
        "upper": constructions(),
    }
