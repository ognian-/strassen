"""Reassign the primary basis on the ten-bit physical wire service."""

from collections import Counter
from itertools import combinations, product

import numpy as np
from sympy import Matrix

from ..fiftyfour.common import past


def menu():
    # Physical address indices use the LV numbering including the zero offers.
    row = past(55, "forced")["proof"]
    X = np.array([[(v >> i) & 1 for i in reversed(range(10))] for v in row["records"]])
    o = np.vstack([np.ones(16, int), X.T, *[x * y for x, y in combinations(X.T, 2)]])
    u = np.array([1, 1, 1, 1, 3, 3, 3, 1, 0, 0])

    def divided(x, z, c):
        f = x @ z + c
        assert not (f % 7).any() and np.array_equal(49 * (f // 7), 7 * f)
        return f // 7

    B = np.vstack([o[row["basis"]], divided(X, u, -3)])
    V = []
    for j in row["supplement"]:
        if j >= 0:
            V.append(o[j])
        else:
            t = -j - 1
            X0 = X.copy()
            X0[:, t] = 1 - X0[:, t]
            v = u.copy()
            v[t] = (-v[t]) % 7
            V.append(divided(X0, v, (u[t] - 3) % 7))
    return B, np.array(V)


def labels(D):
    # Sufficient and necessary gcd condition in the reassigned basis.
    force = sorted({int(np.flatnonzero(x)[0]) for x in D.T if np.count_nonzero(x) == 1})
    assert force == [36, 37]
    pool = sorted(set(np.flatnonzero(D.any(1)).tolist()) - set(force))
    for k in range(2, 7):
        Q = np.array([sorted(force + list(x)) for x in combinations(pool, k - 2)])
        Q = Q[(np.gcd.reduce(D[Q], axis=1) == 1).all(1)]
        if k < 6:
            assert not len(Q)
    return Q


def quote(F, I):
    # F contains the six spare measurements in primary coordinates.
    if not (abs(F) == 1).any(0).all():
        return None
    scale = abs(F).max(1)
    cost = max(min(scale[abs(x) == 1]) for x in F.T)
    G = np.hstack([F, -np.eye(6, dtype=int)])
    L = np.hstack([I, np.zeros((16, 6), int)])
    choices = []
    Z = np.zeros((16, 22), int)
    for j in range(16):
        charge, i = min(
            (abs(L - L[:, j, None] * G[i] * G[i, j]).max(), i)
            for i in np.flatnonzero((scale <= cost) & (abs(F[:, j]) == 1))
        )
        choices.append([int(charge), int(i)])
        Z[j] = -G[i] * G[i, j]
        Z[j, j] += 1
    assert not Z.diagonal().any()
    assert np.array_equal(Z[:, :16] + Z[:, 16:] @ F, np.eye(16))
    price = max(abs(I).max(), max(q for q, i in choices))
    return int(cost), int(price), choices


def relations(F):
    G = np.hstack([F, -np.eye(6, dtype=int)])
    U = np.array(list(product(range(-1, 2), repeat=6))) @ G
    T = U[(abs(U) <= 1).all(1)]
    over = np.flatnonzero(~T.any(0))
    return {"signed": (len(T) - 1) // 2, "over": over.tolist()}


def parts(G):
    components = []
    rows = set(range(6))
    while rows:
        K = {min(rows)}
        while True:
            J = np.flatnonzero(G[sorted(K)].any(0))
            W = set(np.flatnonzero(G[:, J].any(1)).tolist())
            if W == K:
                break
            K = W
        components.append((sorted(K), J.tolist()))
        rows -= K
    assert sorted(j for k, J in components for j in J) == list(range(22))
    return components


def direct(G, L, components):
    # Per-word integral readback, independently after each named erasure.
    Z = np.repeat(L[None, :, :], 22, axis=0)
    charges = []
    for K, J in components:
        U = G[np.ix_(K, J)]
        assert len(K) <= 2
        # The single-supplier rule already gives cap 12.
        box = np.array(list(product(range(-12, 13), repeat=len(K)))) @ U
        for i, q in enumerate(L[:, J]):
            candidates = q + box
            value = abs(candidates).max(1)
            for k, j in enumerate(J):
                r = int(np.argmin(np.where(candidates[:, k] == 0, value, 1000)))
                assert candidates[r, k] == 0 and value[r] <= 12
                Z[j, i, J] = candidates[r]
                charges.append(int(value[r]))
            t = candidates[np.argmin(value)]
            for j in set(range(22)) - set(J):
                Z[j, i, J] = t
    assert max(charges) == abs(Z).max()
    return Z


def repriced(B, V, used, demoted):
    I = np.array(Matrix(B).inv(), int)
    D = V @ I
    G = np.hstack([D, -np.eye(6, dtype=int)])
    L = np.hstack([I, np.zeros((16, 6), int)])
    W = np.vstack([B, V])
    assert not (G @ W).any()
    comp = parts(G)
    Z = direct(G, L, comp)
    for j, T in enumerate(Z):
        assert not T[:, j].any() and np.array_equal(
            T @ (49 * W), 49 * np.eye(16, dtype=int)
        )
    blocks = []
    for K, J in comp:
        opts = []
        for S in combinations(J, len(K)):
            R = Matrix(G[np.ix_(K, S)])
            if abs(R.det()) != 1:
                continue
            opts.append((list(S), -np.array(R.inv(), int) @ G[K]))
        blocks.append(opts)
    stats = Counter()
    best = None
    for blocks_used in product(*blocks):
        S = [j for Q, _ in blocks_used for j in Q]
        P = sorted(set(range(22)) - set(S))
        H = np.vstack([q for _, q in blocks_used])
        assert np.array_equal(H[:, S], -np.eye(6, dtype=int))
        L0 = L + L[:, S] @ H
        assert np.array_equal(L0[:, P] @ W[P], np.eye(16))
        q = quote(H[:, P], L0[:, P])
        moves = 16 - len(set(P) & (set(range(16)) - {demoted}))
        if q is None:
            stats[moves, None] += 1
            continue
        price, whole, choices = q
        stats[moves, price] += 1
        candidate = (
            price,
            whole,
            moves,
            int(abs(L0).max()),
            len(set(S) & set(range(16))),
            P,
            S,
            choices,
        )
        if best is None or candidate < best:
            best = candidate
    return {
        "frame": used,
        "parts": comp,
        "best": best,
        "statuses": [[k, t, n] for (k, t), n in sorted(stats.items(), key=str)],
        "free_caps": abs(Z).max((1, 2)).tolist(),
        "free_output": int(abs(Z).max()),
        "worst_free_inverse": Z[int(np.argmax(abs(Z).max((1, 2))))].tolist(),
    }


def run(times, inputs):
    B, V = menu()
    assert abs(Matrix(B).det()) == 6
    A = np.array(6 * Matrix(V) * Matrix(B).inv(), int)
    assert np.array_equal(A @ B, 6 * V)
    records = []
    for i, j in zip(*np.nonzero(abs(A) == 1), strict=True):
        C, W = B.copy(), V.copy()
        C[j] = V[i]
        W[i] = B[j]
        I = np.array(Matrix(C).inv(), int)
        assert np.array_equal(I @ C, np.eye(16))
        D = W @ I
        Q = labels(D)
        feasible = []
        for J in Q:
            p = quote(D[J], I)
            if p is not None:
                feasible.append((*p[:2], J.tolist(), p[2]))
        ps, pop, J, suppliers = min(feasible)
        records.append(
            {
                "exchange": [int(i), int(j)],
                "intact": int(abs(I).max()),
                "sets": len(Q),
                "single": len(feasible),
                "row": ps,
                "whole": pop,
                "frame": J,
                "suppliers": suppliers,
                "unit": relations(D[J]),
            }
        )
        if i == 9 and j == 2:
            detail = repriced(C, W[J], J, int(j))
    assert len(records) == 9
    return {"pivots": records, "reassigned": detail}
