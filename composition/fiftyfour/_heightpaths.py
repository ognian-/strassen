"""Produce bounded paths. Costs in this file are search priorities only."""

from itertools import pairwise, product

import numpy as np

from ._paired import act, canonical, frame, groups


def common(F, i, j, z):
    h = len(F) // 6
    for bit in (0, 1):
        for _, b, w in F:
            k = frame(h, bit)
            w[k][i] += z * w[k][j]
            b[k][j] -= z * b[k][i]


def local(F, i, j, z):
    assert np.array_equal(F[i][0], F[j][0])
    F[i][2][:] += z * F[j][2]
    F[j][1][:] -= z * F[i][1]


def candidates(X, Y):
    """Strict decrease in the combined absolute entries of X and Y."""
    for i, j, z in product(range(len(X)), range(len(X)), (1, -1)):
        if i == j:
            continue
        a = X[i] + z * X[j]
        b = Y[:, j] - z * Y[:, i]
        cost = int(sum(abs(a)) + sum(abs(b)) - sum(abs(X[i])) - sum(abs(Y[:, j])))
        if cost < 0:
            yield cost, i, j, z, a, b


def coordinate_path(X, Y, m):
    if np.sum(abs(X)) == len(X):
        return []
    for _, i, j, z, a, b in candidates(X, Y):
        if max(abs(a).max(), abs(b).max()) > m:
            continue
        U, V = X.copy(), Y.copy()
        U[i], V[:, j] = a, b
        p = coordinate_path(U, V, m)
        if p is not None:
            return [(0, i, j, z), *p]
    return None


def lifts(L):
    """Try signings with all forest edges positive and with no lifted zeros."""
    n = len(L)
    circles = []
    parts = [{i} for i in range(2 * n)]
    for i, j in zip(*np.nonzero(L)):
        a, b = parts[i], parts[j + n]
        if a == b:
            circles.append((i, j))
        else:
            c = a | b
            for t in c:
                parts[t] = c
    for signs in product((1, -1), repeat=len(circles)):
        X = L.copy()
        for (i, j), e in zip(circles, signs, strict=True):
            X[i, j] = e
        # The floating inverse is only a guess. Check every accepted integer entry.
        if abs(round(np.linalg.det(X))) != 1:
            continue
        Y = np.rint(np.linalg.inv(X)).astype(int)
        assert np.array_equal(X @ Y, np.eye(n))
        yield X, Y


def adjacent(F, k, m):
    for signs in product((1, -1), repeat=len(k) - 1):
        w = F[k[0]][2]
        route = []
        for (j, i), z in zip(pairwise(k), signs, strict=True):
            b = F[j][1] - z * F[i][1]
            w = F[i][2] + z * w
            if max(np.max(abs(b)), np.max(abs(w))) > m:
                break
            route.append((1, i, j, z))
        else:
            return route
    return None


def rigid(c, L, m):
    E = canonical(c)
    for X, Y in lifts(L):
        if abs(Y).max() > m:
            continue
        p = coordinate_path(X, Y, m)
        if p is None:
            continue
        F = act(E, X, Y)
        route = []
        for k in groups(F).values():
            q = adjacent(F, k, m)
            if q is None:
                break
            for _, i, j, z in q:
                local(F, i, j, z)
            route += q
        else:
            return F, [(r, i, j, -z) for r, i, j, z in reversed(route)] + p
    return None


def bases(c, F):
    """Extract the common intact basis and the label bases of a canonical lift."""
    h = len(c)
    E = canonical(c)
    G = groups(F)
    assert all(np.array_equal(a, b) for (a, _, _), (b, _, _) in zip(E, F, strict=True))
    X = np.zeros((h, h), dtype=int)
    Y = X.copy()
    for r, v in enumerate(c):
        i, j = 1 - v // 2, 1 - v % 2
        for k in G[15 - (1 << v)]:
            s, b, w = F[k]
            X[:, r] += s[2 * i + j] * b[frame(h, j, True)][r] * w[frame(h, i)]
            Y[r] -= s[2 * i + j] * w[frame(h, i, True)][r] * b[frame(h, j)]
    Z = act(F, Y, X)
    out = [(X, Y)]
    for k in G.values():
        W, B, w, b = [
            np.column_stack([D[i][l] for i in k]) for D in (E, Z) for l in (2, 1)
        ]

        def coords(A, a):
            ii = [np.flatnonzero(x)[0] for x in A.T]
            return A[ii].T @ a[ii]

        M = coords(W, w)
        N = coords(B, b)
        assert np.array_equal(W @ M, w) and np.array_equal(B @ N, b)
        assert np.array_equal(M @ N.T, np.eye(len(k)))
        out.append((M.T, N))
    return out


def interleave(c, F):
    """Undo one common row or label column addition at a time."""
    GL = bases(c, F)
    W = np.column_stack([w for s, b, w in F])
    B = np.column_stack([b for s, b, w in F])
    S = [None, *groups(F).values()]
    n = len(c)
    route = []
    while True:
        best = None
        for l, (X, Y) in enumerate(GL):
            if np.sum(abs(X)) == len(X):
                continue
            for cost, i, j, z, a, b in candidates(X, Y):
                if l == 0:
                    x = [n + i, 3 * n + i]
                    y = [n + j, 3 * n + j]
                    u, v = W[x] + z * W[y], B[y] - z * B[x]
                else:
                    x, y = S[l][i], S[l][j]
                    u, v = W[:, x] + z * W[:, y], B[:, y] - z * B[:, x]
                if max(np.abs(u).max(), np.abs(v).max()) > 1:
                    continue
                key = (cost, l, i, j, z)
                if best is None or key < best[0]:
                    best = key, x, y, u, v, a, b
        if best is None:
            assert all(np.sum(abs(U)) == len(U) for U, V in GL)
            return route
        (_, l, i, j, z), x, y, u, v, a, b = best
        GL[l][0][i], GL[l][1][:, j] = a, b
        if l == 0:
            route.append((0, i, j, z))
            W[x], B[y] = u, v
        else:
            route.append((1, x, y, z))
            W[:, x], B[:, y] = u, v
