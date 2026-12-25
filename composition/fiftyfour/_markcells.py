"""Common refinement of three lower envelopes, with exact finite and recession ties."""

from math import gcd


def basis():
    return tuple(
        (tuple(int(i == j) for j in range(6)), 63 ^ (1 << i)) for i in range(6)
    )


def dot(v, p):
    return (
        v[0] * p[0]
        + v[1] * p[1]
        + v[2] * p[2]
        + v[3] * p[3]
        + v[4] * p[4]
        + v[5] * p[5]
    )


def cut(cone, w):
    # The rays are extreme. Intersect only adjacent positive-negative pairs.
    A = []
    B = []
    C = []
    for p, T in cone:
        y = dot(w, p)
        if y:
            (A if y > 0 else B).append((y, p, T))
        else:
            C.append((p, T))
    if not B:
        return cone, ()
    if not A:
        return (), cone
    bit = 1 << max(T.bit_length() for _, T in cone)
    boundary = [(p, T | bit) for p, T in C]
    for u, p, J in A:
        for v, q, K in B:
            Z = J & K
            if Z.bit_count() < 4 or any(
                T & Z == Z and P != p and P != q for P, T in cone
            ):
                continue
            L = tuple(u * b - v * a for a, b in zip(p, q))
            d = gcd(*L)
            boundary.append((tuple(s // d for s in L), Z | bit))
    assert len(boundary) >= 5
    return (
        (*boundary, *[(p, T) for _, p, T in A]),
        (*boundary, *[(p, T) for _, p, T in B]),
    )


def refine(cones, L):
    # A representative minimum is enough. All ties are re-evaluated at the end.
    Q = [(u, L[0]) for u in cones]
    for v in L[1:]:
        D = []
        for u, w in Q:
            A, B = cut(u, tuple(b - a for a, b in zip(w, v)))
            if A:
                D.append((A, w))
            if B:
                D.append((B, v))
        Q = D
    return [u for u, _ in Q]


def cells(B):
    # Strictly cheaper intercept and componentwise smaller rates
    # suffice to rule a code out including on the coordinate faces.
    L = []
    parts = {}
    for i, (z, a, b, j, p, q) in sorted(enumerate(B), key=lambda col: col[1][0]):
        g = tuple((z, a, b, a + b - min(j, m), p, q) for m in range(3))
        if any(
            f[0][0] < z
            and all(x <= y for x, y in zip(f[0][1:], g[0][1:]))
            and all(u[3] <= v[3] for u, v in zip(f, g))
            for f in L
        ):
            continue
        if g not in parts:
            parts[g] = 0
            L.append(g)
        parts[g] |= 1 << i
    cones = [basis()]
    for m in range(3):
        F = []
        for g in L:
            v = g[m]
            if not any(all(a <= b for a, b in zip(w, v)) for w in F):
                F.append(v)
        cones = refine(cones, F)
    rays = {}
    found = {}
    for C in cones:
        bank = {}
        for p, _ in C:
            if p not in rays:
                ties = [0] * 3
                small = [10**100] * 3
                for g in L:
                    for m, v in enumerate(g):
                        t = dot(v, p)
                        if t < small[m]:
                            small[m] = t
                            ties[m] = 0
                        if t == small[m]:
                            ties[m] |= parts[g]
                rays[p] = (*ties, int(bool(p[0])) + 2 * int(bool(p[3])))
            a, b, c, j = rays[p]
            pending = {}
            for (x, y, z, k), q in bank.items():
                key = (a & x, b & y, c & z, k | j)
                if key not in bank and key not in pending:
                    pending[key] = tuple(i + v for i, v in zip(p, q))
            bank.update(pending)
            bank.setdefault((a, b, c, j), p)
        for (x, y, z, k), p in bank.items():
            assert x and y and z
            if k & 1:
                found.setdefault((x, y, z, k >> 1), p)
    return found, len(cones), len(rays)
