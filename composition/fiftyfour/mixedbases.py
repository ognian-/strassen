"""Independent column enumeration on unequal corners and all smaller sizes."""

from functools import cache
from itertools import combinations, product

import numpy as np

from ..fortyseven.common import get
from ._paired import act, canonical, groups
from .framegraphs import catalog
from .ternary import binary, code, normal, representatives

CASES = ("0", "00", "01", "02", "03", "001", "002", "003", "012")


@cache
def projectives(n):
    return np.array(
        [
            v
            for v in product((0, 1, -1), repeat=n)
            if any(v) and next(t for t in v if t) == 1
        ]
    )


def inverses(A):
    """Integer determinants and adjugates of a stack of small square matrices."""
    n = A.shape[-1]
    if n == 1:
        return A.copy(), np.ones(len(A), dtype=int)[:, None, None]
    if n == 2:
        V = A[:, ::-1, ::-1].transpose(0, 2, 1) * [[1, -1], [-1, 1]]
    else:
        a, b, c = A.transpose(2, 0, 1)
        V = np.stack([np.cross(x, y) for x, y in [(b, c), (c, a), (a, b)]], axis=1)
    d = (A[:, 0, :] * V[:, :, 0]).sum(1)
    return d[:, None, None], V


@cache
def choices(m, n):
    return np.array(list(combinations(range(m), n)), dtype=int)


def lift_sets(W, B):
    n = W.shape[1]
    # The binary output columns have full rank. Their values at any odd minor
    # already determine a rational column, and also a column modulo four.
    for J in combinations(range(len(W)), n):
        d, M = inverses(W[list(J)][None, :, :])
        if d.item() % 2:
            break
    d, M = d.item(), M[0]
    assert d % 2
    P = projectives(n)
    R = P @ M.T * d
    mod = R[(W @ R.T % 4 != 2).all(axis=0)]
    r = P @ M.T
    r = r[(r % d == 0).all(axis=1)] // d
    r = r[(abs(W @ r.T) <= 1).all(axis=0)]
    out = []
    for i, L in enumerate((r, mod)):
        A = L[choices(len(L), n)].transpose(0, 2, 1)
        piv, V = inverses(A)
        if i == 0:
            H = A[(np.abs(piv[:, 0, 0]) == 1) & (abs(V @ B) <= 1).all(axis=(1, 2))]
            sol = [normal(N) for N in H]
            assert len(sol) > 0
        else:
            H = A[(piv[:, 0, 0] % 2 == 1) & (V @ B % 4 != 2).all(axis=(1, 2))]
        out.append({binary(N) for N in H})
    assert out[0] <= out[1]
    return out, sol


def reach(S):
    """Projective, unordered bases, but edges are single signed additions."""
    ids = {code(X) for X in S}
    assert len(ids) == len(S)
    seen = {code(S[0])}
    Q = S[:1]
    for X in Q:
        for i, j, z in product(range(len(X)), range(len(X)), (1, -1)):
            if i == j:
                continue
            Y = X.copy()
            Y[:, i] += z * X[:, j]
            y = code(normal(Y))
            if y in ids and y not in seen:
                seen.add(y)
                Q.append(Y)
    assert seen == ids
    return len(ids)


def compatible(c, key):
    return all(len({v for i, v in enumerate(c) if r >> i & 1}) == 1 for r in key)


def small(h, t):
    # Use the first h coordinates, padding with singleton coordinate axes.
    return list(t[h:]) == [1 << i for i in range(h, 3)] and all(
        r < 1 << h for r in t[:h]
    )


def key_sets(c, T):
    h = len(c)
    A = T["binary"]
    return [
        [i, j, *K]
        for i, j, *K in T["choices"]
        if small(h, A[i]) and small(h, A[j]) and compatible(c, A[j][:h])
    ]


def at(c, X, Y):
    E = canonical(c)
    F = act(E, X, Y)
    for s, ix in groups(F).items():
        yield s, np.column_stack([F[r][2] for r in ix]), np.array([F[r][1] for r in ix])


def trial(c, T):
    A = T["binary"]
    h = len(c)
    rows = key_sets(c, T)
    D = {n: [tuple(t[:n]) for t in A if small(n, t)] for n in range(1, 4)}
    bases = catalog(T)
    upper = {}
    for n in D:
        L = {
            code(U[:n, :n]): (U[:n, :n], V[:n, :n])
            for U, V in bases
            if small(n, binary(U))
        }
        upper[n] = list(L.values())
    data = []
    for k in sorted({k for i, j, *keys in rows for k in keys}):
        X, Y = [np.array(N)[:h, :h] for N in T["frames"][k]]
        cost = int(max(abs(X).max(), abs(Y).max()))
        labels = []
        for s, W, B in at(c, X, Y):
            n = W.shape[1]
            out, sol = lift_sets(W, B)
            masks = [sum(1 << D[n].index(u) for u in S) for S in out]
            labels.append([s, n, reach(sol), *masks])
        data.append([k, cost, labels])
    # In the upper bound constrain the entire common phase and use only
    # ternary local bases with ternary inverses throughout the second phase.
    large = []
    for t, (U, V) in representatives(bases).items():
        if not small(h, t):
            continue
        X, Y = U[:h, :h].T, V[:h, :h].T
        values = []
        for s, W, B in at(c, X, Y):
            n = W.shape[1]
            L = [M for M, N in upper[n] if max(abs(W @ M).max(), abs(N @ B).max()) <= 2]
            assert {binary(M) for M in L} == set(D[n])
            values.append(reach(L))
        large.append(values)
    return {
        "corners": "".join(map(str, c)),
        "classes": rows,
        "data": data,
        "two": large,
    }


def run(times, inputs):
    T = get("ternary", inputs)
    return {"cases": [trial(tuple(map(int, z)), T) for z in CASES]}
