"""A fourth equal corner makes a whole common move useful with free choice of split."""

from functools import cache

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from ..fiftythree.rigidboxes import evaluation
from ._paired import canonical, groups
from ._writecost import bases, charges, junction
from .writeroutes import state

C = (0,) * 4
EXAMPLE = (714, (359, 777, 149, 149, 524, 558))


@cache
def tables(x):
    E = canonical(C)
    _, T, U = bases(4)
    X, Y = T[x].T, U[x].T
    A = act_binary(E, X, Y)
    values = []
    toll = []
    for k in groups(A).values():
        W = np.column_stack([A[i][2] for i in k])
        B = np.vstack([A[i][1] for i in k])
        L, H = charges(4, (W @ T % 2)[None], (U @ B % 2)[None])
        values.append(L[0])
        toll.append(H[0])
    D = np.array(values)
    H = np.array(toll).transpose(1, 0, 2)
    low, floor = minimums()
    assert (D >= low).all() and (H.min(2).sum(1) >= floor).all()
    return D, H


def act_binary(F, X, Y):
    H = []
    for s, b, w in F:
        m = b % 2
        n = w % 2
        for i in (4, 12):
            m[i : i + 4] = m[i : i + 4] @ Y % 2
            n[i : i + 4] = X @ n[i : i + 4] % 2
        H.append((s % 2, m, n))
    return H


@cache
def minimums():
    """Each nonzero transformed row or column has at least one entry."""
    E = canonical(C)
    _, T, U = bases(4)
    i, j = np.array(junction(4)[0]).T
    low = []
    charge = 0
    for k in groups(E).values():
        _, B, W = E[k[0]]
        a, b, c, d = [int(np.count_nonzero(v[q::8])) for v in (W, B) for q in (0, 4)]
        low.append(a * T.sum(1)[:, j] + c * U.sum(2)[:, i] + b + d)
        charge += b + d
    assert charge == 16
    return np.array(low), charge


def close(A, D):
    """Add every possible sequence of local moves, one label at a time."""
    L = junction(4)[1]
    n = len(L)
    V = []
    rows = np.r_[np.arange(0, L.size + 1, L.shape[1]), L.size + n]
    cols = np.r_[L.ravel(), np.arange(n)]
    for s, T in zip(A, D, strict=True):
        G = csr_matrix((np.r_[T.ravel(), s], cols, rows), shape=(n + 1, n + 1))
        v = dijkstra(G, indices=n)[:n].astype(int)
        # Equality to either the initial fee or a strictly cheaper predecessor
        # verifies the upper bound. The same row checks every triangle inequality.
        assert T.min() > 0 and np.array_equal(v, np.minimum(s, (T + v[L]).min(axis=1)))
        V.append(v)
    return np.array(V)


def start(p):
    A = np.full((6, 840), 10000, dtype=int)
    A[np.arange(6), p] = 0
    return A


def price(A):
    return int(A.sum(0).min())


def route(x, p, steps):
    moves, jump = junction(4)
    S = start(p)
    phases = []
    y = x
    for a in (*steps, None):
        D, H = tables(y)
        V = close(S, D)
        phases.append((y, a, S, V))
        if a is not None:
            S = V + H[a]
            y = int(jump[y, a])
    z = int(V.sum(0).argmin())
    t = price(V)
    # Backtrack to reconstruct one attaining word per label.
    q = [z] * 6
    backward = []
    for y, a, S, V in reversed(phases):
        D, H = tables(y)
        if a is not None:
            backward.append((-1, a))
        for l in range(6):
            while S[l, q[l]] != V[l, q[l]]:
                u = q[l]
                for b, r in enumerate(jump[u]):
                    if V[l, r] + D[l, u, b] == V[l, u]:
                        backward.append((l, int(np.flatnonzero(jump[r] == u)[0])))
                        q[l] = int(r)
                        break
                else:
                    raise AssertionError("no tight predecessor")
    assert tuple(q) == tuple(p)
    E = canonical(C)
    _, T, U = bases(4)
    F = act_binary(E, T[x].T, U[x].T)
    for k, j in zip(groups(F).values(), p, strict=True):
        W = np.column_stack([F[i][2] for i in k]) @ T[j] % 2
        B = U[j] @ np.vstack([F[i][1] for i in k]) % 2
        for l, i in enumerate(k):
            F[i] = (F[i][0], B[l].copy(), W[:, l].copy())
    assert state(C, F)[:2] == (x, list(p))
    result = []
    for l, a in reversed(backward):
        y, q, K, index = state(C, F)
        i, j = moves[a]
        if l < 0:
            i, j = K[i], K[j]
            cost = 0
            for s, b, w in F:
                for k in (4, 12):
                    cost += int(w[k + j] + b[k + i])
                    w[k + i] ^= w[k + j]
                    b[k + j] ^= b[k + i]
            kind = 1
        else:
            i, j = index[l][i], index[l][j]
            cost = int(F[j][2].sum() + F[i][1].sum())
            F[i][2][:] ^= F[j][2]
            F[j][1][:] ^= F[i][1]
            kind = 0
        assert np.array_equal(evaluation(F) % 2, evaluation(E))
        result.append([kind, i, j, cost])
    assert sum(w[-1] for w in result) == t and state(C, F)[1] == [z] * 6
    return {"cost": t, "basis": z, "path": result}


def run(times, inputs):
    x, p = EXAMPLE
    jump = junction(4)[1]
    low, floor = minimums()
    D, H = tables(x)
    V = close(start(p), D)
    upper = price(V)
    best = []
    first = []
    after = []
    for a, y in enumerate(jump[x]):
        B = V + H[a]
        relaxed = price(close(B, low))
        after.append(relaxed)
        E, J = tables(int(y))
        W = close(B, E)
        t = price(W)
        first.append(t)
        if t < upper:
            upper = t
            best = [a]
    assert min(after) + 2 * floor > upper
    second = []
    for a, y in enumerate(jump[x]):
        E, J = tables(int(y))
        W = close(V + H[a], E)
        for b, r in enumerate(jump[y]):
            B = W + J[b]
            relaxed = price(close(B, low))
            record = [a, b, relaxed]
            if relaxed <= upper:
                t = price(close(B, tables(int(r))[0]))
                record.append(t)
                if t < upper:
                    upper = t
                    best = [a, b]
            second.append(record)
    paid = route(x, p, best)
    assert paid["cost"] == upper < price(V)
    baseline = route(x, p, [])
    tables.cache_clear()
    return {
        "source": [x, list(p)],
        "static": baseline,
        "first": first,
        "relaxed": after,
        "second": second,
        "moves": best,
        "minimum": paid,
    }
