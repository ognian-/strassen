"""Prices for all tariffs of the anonymous (i, 0) game with a downstream trade."""

from ..fiftythree._serial import graph, paired


def downstream(P, d, U):
    p, u, v = P
    X, Y, Z = 9 * U + u, 8 * U + v, p + 4 * U
    Q = paired(graph(0, True), P, d, U)
    A = Q[0][0][0]
    B = Q[1][0][0]
    assert A == min(p, 17 * U)
    assert B == min(2 * p, max(p + 9 * U, 25 * U), 26 * U)
    if p >= 9 * U:
        R = max(X + B, 25 * U + min(Y, Z) + d), max(X + B, 25 * U + min(Y, Z))
        C2 = max(Y + B, 26 * U + Z)
        # When a pair is substituted after a column, the tree must
        # substitute it for both marks. The first coordinate may not be
        # independently capped on the row tree.
        C = max(Y + B, 26 * U + X, 17 * U + d), max(Y + B, 26 * U + X)
        from ..fiftythree._serial import prune

        assert Q[2] == prune([R, C, (C2, C2), (B + Z, B + Z)])
    else:
        assert Q[2] == [(B + Z,) * 2]
    return Q


def case(i, P, d, U):
    p, u, v = P
    X, Y, Z = 9 * U + u, 8 * U + v, p + 4 * U
    Q = downstream(P, d, U)
    A = Q[0][0][0]
    B = Q[1][0][0]
    if len(Q[2]) == 1:
        return "common", None
    K = (25 * i + 17) * U + B
    D = Q[2][0][0] - B
    assert X <= D <= Z
    if p <= 16 * U:
        assert 9 * U < p and max(X, Y) <= D and B >= 9 * U + A
        F1 = min(K, (i + 1) * p + 9 * i * U + A + p)
        F = 0
        for n in range(i):
            F = min(d + F, max(p - 9 * U + F, Z - D))
        T = min(K + D + (i + 1) * d, max(Z + F1, (i + 1) * p + 9 * i * U + B + D + F))
        return "cheap", [T, T]
    if Y > Z:
        t = p - 16 * U
        w = Y - Z
        assert D == Z and d > min(t, U)
        if 3 * t <= 2 * U:
            m = min(i * d + w, i * min(d, p - 9 * U) + i * t)
            n = U + min(w, (i - 1) * t)
            g = max(min((p - 8 * U) * i - p * k, w + k * t) for k in range(i // 2 + 1))
            T = 25 * i * U + p + B + D + max(m, n, g - i * (U - t))
            return "threecells", [T, T]
        from ._dear import light, optimum

        if p >= 17 * U:
            T = B + D + optimum(i, p, w, d, U)
            return "dear", [T, T]
        T = 25 * i * U + p + B + D + min(max(L) for _, L in light(i, p, w, d, U))
        return "flexible", [T, T]
    if d > p - 9 * U:
        t = p - 16 * U
        q = p - 9 * U
        eta = d - q
        z = Z - D
        r = min(eta, max(0, z - q))
        from ._dear import plateau

        L = plateau(eta, q, r, U)
        paired = i * t + r
        if i == 1:
            paired = max(paired, U + z - q)
        E = min(i * eta, i * U + (i - 1) * eta + L, paired)
        T = max(K + Z, (25 * i) * U + p + i * q + B + D + E)
        return "highfee", [T, T]
    assert D >= max(X, Y)
    t = p - 16 * U
    if i * d >= U:
        T = K + min(D + (i + 1) * d, max(Z, D + i * d + t - U))
        return "largecovered", [T, T]
    r = min(t, U)
    W, L = Q[2][-1]
    W -= B
    L -= B
    assert (
        D == min(Z, max(Y, U - r + X)) and W == max(X, Y + d - r) and L == max(X, Y - r)
    )
    assert Q[2] == [(D + B, D + B), (W + B, L + B)] and d > r

    def value(h, l):
        return K + min(h + (i + 1) * d, max(Z, h + i * d + t - U, max(l, Y) + t))

    S = value(D, L)
    H = min(value(D, D), value(W, L))
    assert 0 <= H - S <= max(0, min(U - i * d, t, (i + 1) * d - U - t))
    return "core", [S, H]
