"""The thirteen-edit boundary on eight multiplication blocks."""

from collections import Counter
from itertools import combinations_with_replacement, product

import numpy as np

from .rigidboxes import blocks, cycle, lower, mixed, projected, rank, transpose


def patterns():
    assert min(min(lower(8, m)) for m in range(16)) > 2
    table = blocks()
    assert all(r[3:] == [0, 0, 0] for r in table if r[:2] == [1, 1])
    J = [r for r in table if 0 < r[2] <= 2]
    choices = []
    for n in range(3):
        for r in combinations_with_replacement(J, n):
            i, j, e = [sum(a[k] for a in r) for k in range(3)]
            if i != j or e > 2:
                continue
            for p in range(3):
                q = 8 - n - p
                if 4 * p + q + i != 13:
                    continue
                choices.append([p, q, [z[:3] for z in r]])
    # No extra supplies can yield the same score with a smaller
    # requirement on the true entries. The annihilator must leave
    # every covered coordinate free, so every covered position
    # requires two genuine entries.
    for i, j in [(1, 3), (3, 3), (2, 2)]:
        M = []
        for m in range(16):
            if m.bit_count() > min(i, j):
                continue
            f = sum((m & (3 << k)) == (3 << k) for k in (0, 2))
            g = sum((transpose(m) & (3 << k)) == (3 << k) for k in (0, 2))
            gap = 3 * (max(0, 2 * (i - f) - 3) + max(0, 2 * (j - g) - 3)) + 2 - i - j
            if gap <= 2:
                M.append(m)
        if i == 3:
            assert all(m.bit_count() == 3 for m in M)
        if i == 1:
            assert not M
    return choices


def kernel(A):
    A = A.copy() % 2
    J = []
    h = 0
    for i in range(A.shape[1]):
        t = np.flatnonzero(A[h:, i])
        if len(t) == 0:
            continue
        A[[h, h + t[0]]] = A[[h + t[0], h]]
        R = np.flatnonzero(A[:, i])
        A[R[R != h]] ^= A[h]
        h += 1
        J.append(i)
    V = np.eye(A.shape[1], dtype=int)[[x for x in range(A.shape[1]) if x not in J]]
    V[:, J] = V @ A[:h].T % 2
    assert (V @ A.T % 2 == 0).all()
    return V


def matrix(P, T, chain=False):
    n = len(T) + int(chain)
    size = len(P[0])
    G = np.kron(np.eye(n, dtype=int), np.block([[P[0], P[1]], [P[2], P[3]]]))
    for k, (i, j, s) in enumerate(T):
        a = size * (2 * ((k + 1) % n) + i)
        b = size * (2 * k + j)
        G[a : a + size, b : b + size] ^= P[s]
    return G


def beta(T, rev):
    # Every product must annihilate the kernel of this component.
    # Record the full binary solution space per short vector.
    G = []
    for q in range(1, 16):
        P = projected(q)
        A = matrix(P, T)
        if rank(A) < 11:
            continue
        G.append((P, kernel(A.T if rev else A)))
    H = []
    for u in range(1, 16):
        R = []
        for P, K in G:
            S = sum(P[i] for i in range(4) if u >> i & 1)
            for x in K:
                R.extend(S @ x.reshape(-1, 3).T % 2)
        H.append(kernel(np.array(R)))
    return rank(np.concatenate(H)), [len(a) for a in H]


def inv(A):
    C = A.copy() % 2
    B = np.eye(len(C), dtype=int)
    for i in range(len(C)):
        t = np.flatnonzero(C[i:, i])[0] + i
        C[[i, t]] = C[[t, i]]
        B[[i, t]] = B[[t, i]]
        R = np.flatnonzero(C[:, i])
        C[R[R != i]] ^= C[i]
        B[R[R != i]] ^= B[i]
    assert np.array_equal(A @ B % 2, np.eye(len(C), dtype=int))
    return B


def traces(G, U=None, V=None):
    if U is None:
        U = V = list(range(len(G)))
    J = inv(G[U, :][:, V])
    D = np.zeros(G.shape, dtype=int)
    D[np.ix_(V, U)] = J
    F = []
    # Vanishing on the entire tensor product is tested at its units.
    for i, j in product(range(len(G) // 4), repeat=2):
        t = D[4 * j : 4 * j + 4, 4 * i : 4 * i + 4]
        H = [int(np.trace(t @ mixed(x)) % 2) for x in np.eye(4, dtype=int)]
        if any(H):
            F.append([i, j, H])
    return F


def inverse_cases():
    W = list(map(mixed, np.eye(4, dtype=int)))
    assert not traces(matrix(W, [], True))
    for j in range(4):
        U = [i for i in range(4) if not any(W[j ^ 1][i])]
        V = [i for i in range(4) if not any(W[j ^ 2][:, i])]
        assert not traces(W[j], U, V)
    out = []
    for i, j, s in product(range(2), range(2), range(4)):
        for path in (True, False):
            if s == 2 * i + j and not path:
                continue
            h = []
            for a, b, x in [(i, j, s), (j, i, (s % 2) * 2 + s // 2)]:
                G = matrix(W, [(a, b, x)], path)
                assert rank(G) == len(G)
                h.append(traces(G))
            assert not h[0] or not h[1]
            out.append([[i, j, s], path, h])
    # A two-cycle with the same missing corner. Change the
    # multiplicity basis so the two by two all-ones matrix
    # has just a single off-diagonal entry.
    S = np.array([[1, 1], [0, 1]])
    assert np.array_equal(
        S @ np.ones((2, 2), dtype=int) @ S % 2, np.array([[0, 0], [1, 0]])
    )
    a, b, c, d = W
    Z = np.zeros_like(a)
    G = np.block([[c, d, Z], [a, Z, b], [Z, Z, d]])
    U = list(range(8)) + [9, 11]
    V = list(range(4)) + [4, 5] + list(range(8, 12))
    assert not c[[1, 3], :].any() and not b[:, [0, 1]].any()
    assert not traces(G, U, V)
    return {"exceptions": out, "cycleInverse": inv(G[U, :][:, V]).tolist()}


def run(times, inputs):
    hist = Counter()
    P = list(map(projected, (6, 7, 9, 11, 13, 14)))
    controls = []
    for n in (2, 3):
        for T in product(product(range(2), range(2), range(4)), repeat=n):
            h = max(cycle(A, T) for A in P)
            assert h >= 6 * n - 1
            hist[n, h] += 1
            if n == 2 and h == 11:
                x, y = beta(T, False), beta(T, True)
                assert (min(x[0], y[0]) == 4) == (T[0] == T[1])
                assert T[0] != T[1] or T[0][2] == 2 * T[0][0] + T[0][1]
                R = np.eye(4, dtype=int)
                F = matrix(
                    [R[:, i].reshape(4, 1) @ R[:, 0].reshape(1, 4) for i in range(4)], T
                )
                # Reconstruct the two original outer ranks directly.
                Q = F[:, ::4].reshape(4, 4, 4)
                assert rank(Q.reshape(4, 16)) == rank(Q.T.reshape(4, 16)) == 4
                controls.append([T, x, y])
    return {
        "patterns": patterns(),
        "cycles": sorted(hist.items()),
        "controls": controls,
        "trace": inverse_cases(),
    }
