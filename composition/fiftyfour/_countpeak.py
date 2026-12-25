"""Conditional prefix prices on the ten hardest clients."""

from functools import cache

import numpy as np

from ._counts import answers, losses, subs, table

D = 1023
INFTY = 1 << 20
NAMES = np.arange(1024)
ROUND = np.array([0, *[1 << (i - 1).bit_length() for i in range(1, 65536)]], np.int32)
L, R = [], []
for i in range(1, 1024):
    z = np.asarray(subs(i ^ (i & -i)))
    L.append(i ^ z)
    R.append(z)
L, R = np.concatenate(L), np.concatenate(R)


@cache
def brief(M):
    return sum(1 << j for j, h in enumerate(table()[3]) if M >> h & 1)


@cache
def menus(B, w):
    A = table()[2][w]
    C = {}
    for v in subs(B):
        m = brief(A[v])
        if m:
            a, b = answers(w, v)
            if m not in C:
                C[m] = [(a, v), (b, v)]
            else:
                C[m] = [min((a, v), C[m][0]), min((b, v), C[m][1])]
    return tuple(tuple(sorted((m, *k[j]) for m, k in C.items())) for j in (0, 1))


def minimal(D):
    return tuple(
        (m, c)
        for m, c, _ in D
        if not any(n != m and n & m == m and b <= c for n, b, _ in D)
    )


@cache
def cover(D):
    work = {0: 0}
    for v, b in D:
        for i, k in tuple(work.items()):
            if k + (1 << b) < work.get(i | v, INFTY):
                work[i | v] = k + (1 << b)
    Q = np.full(1024, 65535, np.int32)
    for k, v in work.items():
        Q[k] = v
    for j in range(10):
        M = Q.reshape((-1, 2, 1 << j))
        np.minimum(M[:, 0], M[:, 1], out=M[:, 0])
    return ROUND[Q]


@cache
def prices(B, w, j):
    return cover(minimal(menus(B, w)[j]))


def inner(X, k, clip, j):
    R = [X & ~D for D in losses(k)]
    table = []
    for u in subs(X):
        S = sum(prices(B, u & B if clip else u, j) for B in R)
        table.append(ROUND[np.minimum(S, 65535)])
    return np.stack(table)


def partner(D, Z):
    # Minimum mass to cover each subfamily by early announcements.
    total = D.copy()
    link = np.zeros_like(total)
    for j in range(2, 11):
        x = Z[j]
        a, b = L[x], R[x]
        W = D[a] + total[b]
        np.minimum.at(total, a | b, W)
        ok = (total[a | b] == W) & (b != 0) & (D[a | b] != W)
        link[(a | b)[ok]] = a[ok]
    return total, link


@cache
def groups():
    return {
        j: np.where((np.bitwise_count(L | R) == j) & (R != 0))[0] for j in range(2, 11)
    }


@cache
def hardbits(M):
    return sum(1 << i for j, i in enumerate(table()[3]) if M >> j & 1)


def labels(B, w, j, M):
    L = menus(B, w)[j]

    @cache
    def opt(N):
        if not N:
            return 0, []
        return min(
            (a + (1 << b), [(m & N, v, b), *Y])
            for m, b, v in L
            if m & N & -N
            for a, Y in [opt(N & ~m)]
        )

    x, Z = opt(M)
    p = (x - 1).bit_length()
    return p, [[z, v, p - b, b] for z, v, b in Z]


def unique(H, q, V):
    # Recover the least root mass when the same mask must have
    # a single name. Relaxation q is a lower bound at every node.
    @cache
    def candidates(T):
        J = np.array(subs(T ^ (T & -T))) ^ (T & -T)
        u, i = np.where((H[:, J] + q[T ^ J]) <= V)
        return sorted(
            (int(H[z, J[l]] + q[T ^ J[l]]), int(H[z, J[l]]), int(J[l]), int(z))
            for z, l in zip(u, i)
        )

    def walk(T, used, limit):
        if not T:
            return 0, []
        best = limit + 1
        L = None
        for lower, a, i, z in candidates(T):
            if lower >= best:
                break
            if z in used:
                continue
            b, S = walk(T ^ i, used | {z}, best - 1 - a)
            if S is not None and b + a < best:
                best, L = b + a, [(i, z), *S]
                if best == q[T]:
                    break
        return best, L

    return walk(D, set(), V)


def optimum(X, k, clip, j):
    H = inner(X, k, clip, j)
    I = np.argmin(H, axis=0)
    A = H.min(axis=0)
    q, link = partner(A, groups())
    Q = int(q[-1])
    W = (Q - 1).bit_length()
    plan = []
    y = D
    while y:
        i = int(link[y]) or y
        plan.append((i, int(I[i])))
        y ^= i
    v = Q
    if len({j for i, j in plan}) < len(plan):
        v, plan = unique(H, q, 1 << W)
        if plan is None:
            v, plan = unique(H, q, 1 << (W + 1))
        assert plan is not None
    h = (v - 1).bit_length()
    U = []
    for i, z in plan:
        u = subs(X)[z]
        Z = [labels(B, u & B if clip else u, j, i) for B in [X & ~d for d in losses(k)]]
        a = int(H[z, i]).bit_length() - 1
        assert (sum(1 << b for b, _ in Z) - 1).bit_length() == a
        U.append([i, u, h - a, [[a - b, L] for b, L in Z]])
    return [h, v, U, W, Q]
