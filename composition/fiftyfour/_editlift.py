"""Integral lift of individual binary products on 2a blocks with R+k=7a.

Put the k singly edited blocks first. Each remaining block is intact.
A grouped list needs only its projected full-rank short groups and the edits.
"""

import numpy as np

from ..fiftythree._pairing import coefficients, integral_basis, pack
from ..fiftythree.rigidboxes import evaluation
from ._editframes import (
    ANCHORS,
    TRIPLES,
    binary,
    direct,
    exact,
    independent,
)
from ._paired import groups


def inverse(X):
    return coefficients(X, np.eye(len(X), dtype=int))


def sorted_full(P):
    return sorted(
        ((pack(s), n, w) for s, n, w in P if pack(s) in ANCHORS), key=lambda q: q[0]
    )


def full_frame(P):
    full = sorted_full(P)
    X = np.vstack([w.reshape(2, -1) for _, n, w in full]) % 2
    return tuple(s for s, n, w in full), X


def kernel(A):
    b = len(A.T)
    I = np.eye(b, dtype=int)
    cols = independent(A)
    return (I + I[:, cols] @ coefficients(A[:, cols], A)) % 2


def adapt(anchors, X, edits):
    """Split im P, ker Q and the matched summand of each full-label group."""
    Y = inverse(X)
    k = len(edits)
    T = np.eye(len(anchors), dtype=int)
    owned = [None] * k
    for t, s in enumerate(TRIPLES):
        g = [i for i, a in enumerate(anchors) if a == s]
        D = [i for i, e in enumerate(edits) if e == t]
        assert len(g) >= len(D)
        if not g:
            continue
        row = [i for i, e in enumerate(edits) if e == t ^ 1]
        col = [i for i, e in enumerate(edits) if e == t ^ 2]
        P = X[[2 * i + (1 - t // 2) for i in g], :k]
        Q = Y[:k, [2 * i for i in g]]
        M = P[:, D]
        B = Q[D, :]
        assert np.array_equal(B @ M % 2, np.eye(len(D)))
        J = (np.eye(len(g), dtype=int) - M @ B) % 2
        V = np.column_stack([M, P[:, row], kernel(Q[D + col, :]), J])
        U = V[:, independent(V)]
        assert U.shape == (len(g), len(g))
        T[np.ix_(g, g)] = U
        for i, j in zip(D, g[: len(D)], strict=True):
            owned[i] = j
    Z = np.kron(inverse(T), np.eye(2, dtype=int)) @ X % 2
    validate(anchors, Z, edits, owned)
    return Z, owned


def validate(anchors, X, edits, owned):
    Y = inverse(X)
    for j, s in enumerate(anchors):
        P = X[2 * j : 2 * j + 2, : len(edits)]
        Q = Y[: len(edits), 2 * j : 2 * j + 2]
        if s not in TRIPLES:
            assert not (P.any() or Q.any())
            continue
        t = TRIPLES.index(s)
        assert not P[t // 2].any() and np.array_equal(Q[:, 0], Q[:, 1])
        a = list(np.flatnonzero(P[1 - t // 2]))
        b = list(np.flatnonzero(Q[:, 0]))
        if j in owned:
            assert a == b == [owned.index(j)]
        else:
            assert not (a and b)
            assert all(edits[i] == t ^ 1 for i in a) and all(
                edits[i] == t ^ 2 for i in b
            )


def dual_basis(K, L, own):
    """Complete an integral injection and specified left inverse to dual bases."""
    m, k = K.shape
    E = np.eye(m, dtype=int)
    first = E[:, own]
    tail = E[:, [j for j in range(m) if j not in own]]
    diag = first.T @ K
    assert np.array_equal(diag @ diag, np.eye(k)) and np.array_equal(L @ K, np.eye(k))
    A = np.column_stack([K, (E - K @ L) @ tail])
    B = np.vstack([L, tail.T @ (E - K @ diag @ first.T)])
    assert np.array_equal(A @ B, E)
    return A, B


def axes(anchors, edits, X, owned):
    """In each equal unit group insert the requested normalized coordinate terms."""
    P = direct(anchors)
    Y = inverse(X)
    m = len(X)
    K = np.zeros((m, len(edits)), dtype=int)
    L = K.T.copy()
    F = []
    for s, indices in groups(P).items():
        D = [j for j, t in enumerate(edits) if 1 << t == s]
        if not D:
            F.extend(P[i] for i in indices)
            continue
        a = [i // 7 for i in indices]
        t = edits[D[0]]
        r, c = divmod(t, 2)
        A = X[np.ix_([2 * i + 1 - r for i in a], D)]
        B = Y[np.ix_(D, [2 * i for i in a])]
        # Nonparticipating permutation anchors have zero rows in both arrays.
        U, V = dual_basis(A, B, [a.index(owned[i]) for i in D])
        N = np.column_stack([P[i][1] for i in indices]) @ U
        W = np.column_stack([P[i][2] for i in indices]) @ V.T
        for j, (n, w) in enumerate(zip(N.T, W.T, strict=True)):
            if j < len(D):
                assert (
                    not n.reshape(2, m)[1 - c].any()
                    and not w.reshape(2, m)[1 - r].any()
                )
                K[:, D[j]] = n.reshape(2, m)[c]
                L[D[j]] = w.reshape(2, m)[r]
            else:
                F.append((P[indices[0]][0], n, w))
    assert np.array_equal(K % 2, X[:, : len(edits)]) and np.array_equal(
        L % 2, Y[: len(edits)]
    )
    H, R = dual_basis(
        K, L, [2 * j + 1 - t // 2 for j, t in zip(owned, edits, strict=True)]
    )
    return F, H, R


def block_action(F, X, Y):
    assert np.array_equal(X @ Y, np.eye(len(X)))
    return [
        (s, (n.reshape(2, -1) @ Y.T).flatten(), (w.reshape(2, -1) @ X).flatten())
        for s, n, w in F
    ]


def frame(anchors, edits, X):
    """Return one signed realization and the binary intact frame still to install."""
    X, own = adapt(anchors, X, edits)
    F, H, R = axes(anchors, edits, X, own)
    A = R @ X % 2
    k = len(edits)
    assert np.array_equal(A[:k], np.eye(len(X))[:k]) and not A[k:, :k].any()
    return block_action(F, H, R), A[k:, k:]


def install(F, V, k):
    U, I = integral_basis(V)
    X = np.eye(len(V) + k, dtype=object)
    Y = X.copy()
    X[k:, k:], Y[k:, k:] = U, I
    return block_action(F, X, Y)


def locals_for(F, P):
    """Column and row addresses of the given binary factors in the lifted groups."""
    G = groups(P)
    assert G.keys() == groups(F).keys()
    for s, I in groups(F).items():
        slots = G[s]
        W, N, w, n = [
            np.column_stack([Q[i][u] for i in J])
            for Q, J, u in ((F, I, 2), (F, I, 1), (P, slots, 2), (P, slots, 1))
        ]
        T = coefficients(W % 2, w % 2)
        assert np.array_equal(N % 2 @ inverse(T).T % 2, n % 2)
        yield F[I[0]][0], W, N, slots, T


def finish(F, P):
    out = [None] * len(P)
    for s, W, N, J, T in locals_for(F, P):
        U, V = integral_basis(T)
        for i, w, n in zip(J, (W @ U).T, (N @ V.T).T, strict=True):
            out[i] = s, n, w
    assert all(
        np.array_equal(a % 2, b % 2)
        for p, q in zip(P, out, strict=True)
        for a, b in zip(p, q, strict=True)
    )
    return out


def lift(P, edits):
    """Any exact binary list with the stated edit pattern. Preserve the term order."""
    binary(P, edits)
    anchors, X = full_frame(P)
    F, V = frame(anchors, edits, X)
    O = finish(install(F, V, len(edits)), P)
    assert np.array_equal(evaluation(O), exact(len(X), edits))
    return O


def from_projection(H, edits):
    """Use only the six invertible-label matrices restricted to intact blocks.

    Return integer products up to changes within edits of each type. The
    intact group matrices are specified over F2 in w n-transpose order.
    """
    from ._editframes import factors, flat, groupmat, vector

    if not H or not H.keys() <= set(ANCHORS):
        raise ValueError("use only invertible short labels")
    F = sorted_full(factors(H))
    anchors = tuple(s for s, n, w in F)
    m = 2 * len(anchors)
    k = len(edits)
    A = np.vstack([w.reshape(2, -1) for _, n, w in F])
    B = (
        np.hstack([n.reshape(2, -1).T @ vector(s, 4).reshape(2, 2).T for s, n, w in F])
        % 2
    )
    if A.shape != (m, m - k) or not np.array_equal(B @ A % 2, np.eye(m - k)):
        raise ValueError("projected bases are not dual")
    R = (np.eye(m, dtype=int) - A @ B) % 2
    X = np.column_stack([np.zeros((m, k), dtype=int), A])
    for t in range(4):
        D = [i for i, v in enumerate(edits) if v == t]
        keep = np.repeat([s in (TRIPLES[t], TRIPLES[t ^ 1]) for s in anchors], 2)
        use = np.repeat([s in (TRIPLES[t], TRIPLES[t ^ 2]) for s in anchors], 2)
        L = R[:, use] * keep[:, None]
        j = independent(L)
        if len(j) != len(D):
            raise ValueError("mismatched type rank")
        X[:, D] = L[:, j]
    G, V = frame(anchors, edits, X)
    O = install(G, V, k)
    assert np.array_equal(evaluation(O), exact(m, edits))
    assert flat(groupmat(O, k, True)) == flat(H)
    return O


def isolated(P, edits, corner):
    """D=1 second case, after removing full erasures. Singleton block last."""
    from ._editframes import factors, groupmat

    m = 2 * len(edits) + 1
    assert len(P) == 6 * len(edits) + 1
    T = np.zeros((4, 2 * m, 2 * m), dtype=int)
    keep = [j for j in range(2 * m) if (j + 1) % m]
    T[np.ix_(range(4), keep, keep)] = exact(m - 1, edits)
    r, c = divmod(corner, 2)
    T[corner, (c + 1) * m - 1, (r + 1) * m - 1] = 1
    assert np.array_equal(evaluation(P) % 2, T)
    F = []
    I = np.eye(2 * m, dtype=int)
    if edits:
        H = {s: A[np.ix_(keep, keep)] for s, A in groupmat(P).items()}
        U = I[keep, :]
        for s, b, w in lift(factors(H), edits):
            F.append((s, b @ U, w @ U))
    F.append((np.eye(4, dtype=int)[corner], I[(c + 1) * m - 1], I[(r + 1) * m - 1]))
    out = finish(F, P)
    assert np.array_equal(evaluation(out), T)
    return out
