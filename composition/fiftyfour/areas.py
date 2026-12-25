"""All degrees and changing the area of one projective line."""

from itertools import combinations
from math import comb, sqrt

import numpy as np
from scipy.sparse import csr_matrix, diags, eye


def subsets(m, p):
    return [sum(1 << j for j in c) for c in combinations(range(m), p)]


def up(m, source, target, weight=1):
    index = {s: i for i, s in enumerate(target)}
    rows, cols, data = [], [], []
    for j, u in enumerate(source):
        for v in range(m):
            if not u >> v & 1:
                rows.append(index[u | 1 << v])
                cols.append(j)
                data.append(weight if v == m - 1 else 1)
    return csr_matrix(
        (data, (rows, cols)), shape=(len(target), len(source)), dtype=np.int64
    )


def basis(m, p, S):
    """Integral columns. Record the larger endpoint of every pair."""
    if p * 2 > m:
        return [], csr_matrix((len(S), 0), dtype=np.int64)
    index = {s: i for i, s in enumerate(S)}
    rows, cols, data = [], [], []
    heads = []
    for s in sorted(S):
        stack = []
        v = {0: 1}
        for j in range(m):
            if s >> j & 1:
                if not stack:
                    break
                k = stack.pop()
                v = {
                    **{t | 1 << j: a for t, a in v.items()},
                    **{t | 1 << k: -a for t, a in v.items()},
                }
            else:
                stack.append(j)
        else:
            for t, a in v.items():
                rows.append(index[t])
                cols.append(len(heads))
                data.append(a)
            heads.append(s)
    r = comb(m, p) - (comb(m, p - 1) if p else 0)
    assert len(heads) == r
    H = csr_matrix((data, (rows, cols)), shape=(len(S), r), dtype=np.int64)
    C = H[[index[s] for s in heads], :].tocoo()
    assert np.all(C.row <= C.col) and np.all(C.diagonal() == 1)
    return heads, H


def projector(m, S):
    """Each generator maps one basis squarefree class to another."""
    n = 2**m
    dual = [((n - 1) ^ s) for s in S]
    I = np.array(S)
    J = np.array(dual)
    assert np.all((I & J) == 0) and np.all((I | J) == n - 1)
    assert sorted(dual) == sorted(subsets(m, m - S[0].bit_count()))
    P = csr_matrix((np.ones(len(S), dtype=np.int64), (I, I)), shape=(n, n))
    # A cycle of slots, and one noninvertible integral map.
    A = csr_matrix(
        (np.ones(len(S), dtype=np.int64), (I, np.roll(I, -1))), shape=P.shape
    )
    B = csr_matrix(([2], ([S[0]], [S[-1]])), shape=P.shape, dtype=np.int64)
    assert not (A @ A.T - P).nnz and not (P @ B - B).nnz
    assert (A @ B - B @ A).nnz == 2 * int(len(S) > 1)
    return P


def eigenspaces(m, p, spaces, V, weight, num=3, den=2):
    n = m - 1
    k = m - 2 * p + 1
    small = subsets(n, p)
    _, X = basis(n, p, small)
    U = up(n, subsets(n, p - 1), small)
    head, Y = basis(n, p - 1, subsets(n, p - 1))
    index = {s: i for i, s in enumerate(spaces)}
    new = 1 << n

    # Embed the old and mixed blocks in the declared order.
    def embed(L, H, f):
        R = csr_matrix(
            ([1] * len(L), ([index[s | f] for s in L], range(len(L)))),
            shape=(len(spaces), len(L)),
            dtype=np.int64,
        )
        return R @ H

    old = embed(small, X, 0)
    L = embed(small, U @ Y, 0)
    R = embed(subsets(n, p - 1), Y, new)
    G = Y.T @ Y
    assert not (old.T @ L).nnz and not (L.T @ L - k * G).nnz
    assert X.shape[1] + Y.shape[1] == V.shape[1]
    assert sum(bool(s & new) for s in weight) == len(head)
    # q=num/den, with a different scale on the two integral blocks.
    raw = diags([num if s & new else den for s in spaces], dtype=np.int64) @ V
    for j, s in enumerate(weight):
        if not s & new:
            assert not (raw[:, j] - den * V[:, j]).nnz
    dw = up(m, subsets(m, p - 1), spaces, weight=den).T
    # den/num is the reciprocal last weight.
    D = dw.tocsr()
    for t, col in enumerate(D.indices):
        if D.data[t] == 1:
            D.data[t] = num
        else:
            assert spaces[col] & new
    assert not (D @ raw).nnz
    assert not (D @ (den * L - num * k * R)).nnz
    # Dot products before normalizing the two changing mixed bases.
    Q = L - k * R
    A = den * L - num * k * R
    assert not (Q.T @ A - k * (den + num * k) * G).nnz
    assert not (A.T @ A - k * (den**2 + num**2 * k) * G).nnz
    if 2 * p == m:
        assert not (2 * (raw.T @ raw) - (num**2 + den**2) * (V.T @ V)).nnz
    return [X.shape[1], Y.shape[1], k]


def audit(m):
    groups = [subsets(m, p) for p in range(m + 1)]
    Z = csr_matrix((2**m, 2**m), dtype=np.int64)
    prev = csr_matrix((1, 0), dtype=np.int64)
    profiles = []
    for p, S in enumerate(groups):
        P = projector(m, S)
        assert not (P @ Z).nnz and not (P @ P - P).nnz
        Z = Z + P
        M = up(m, S, groups[p + 1]) if p < m else csr_matrix((0, 1), dtype=np.int64)
        I = eye(len(S), dtype=np.int64)
        assert not (M.T @ M - prev @ prev.T - (m - 2 * p) * I).nnz
        # The all-ones class, degree boundary controls, the ordinary primitive and metric.
        heads, V = basis(m, p, S)
        assert not (prev.T @ V).nnz
        if p > 0:
            assert not np.any(V.sum(axis=0))
        v = [V.shape[1], len(S) - 1]
        if p and 2 * p <= m:
            v.extend(eigenspaces(m, p, S, V, heads))
        profiles.append(v)
        prev = M
    assert not (Z - eye(2**m, dtype=np.int64)).nnz
    return {"by_degree": profiles, "all_slots": int(Z.nnz), "products": 3**m}


def numerical():
    rows = []
    for m in range(2, 9):
        for p in range(1, m // 2 + 1):
            S = subsets(m, p)
            _, V = basis(m, p, S)
            H = V.toarray()
            for q in (1.5, sqrt(2), 7.0):
                scale = np.array([q if j >> (m - 1) else 1 for j in S])
                W = scale[:, None] * H
                G = q / scale**2
                assert np.allclose(W.T @ (G[:, None] * W), q * H.T @ H)
                A = np.linalg.qr(H)[0]
                B = np.linalg.qr(W)[0]
                sigma = np.linalg.svd(A.T @ B, compute_uv=False)
                k = m - 2 * p + 1
                mixed = comb(m - 1, p - 1) - (comb(m - 1, p - 2) if p > 1 else 0)
                c = (1 + k * q) / sqrt((1 + k) * (1 + k * q * q))
                assert np.allclose(sigma[:-mixed], 1) and np.allclose(sigma[-mixed:], c)
                rows.append([m, p, q, mixed, c])
    return rows


def run(times, inputs):
    # Multiplication on basis classes is disjoint union. Count each left term's
    # admissible right factors as an independent squarefree product control.
    for m in range(2, 13):
        assert sum(2 ** (m - k.bit_count()) for k in range(1 << m)) == 3**m
    return {
        "carriers": {m: audit(m) for m in range(2, 13)},
        "cross_checks": numerical(),
    }
