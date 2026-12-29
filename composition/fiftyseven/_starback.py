"""Send a forced supplementary scalar back through the same contrast."""

from itertools import combinations

from ._singlecell import board, disjoint, dot, scalar, sign


def inherited(r, z, Y, q):
    T, u, _, F, _ = r
    H = [[sign(t, s) for s in Y] for t in range(16)]
    col = [(1 - z) * sign(t, 1) - z * sign(t, 2) for t in range(16)]
    h = [sum(dot(t, s) * x for s, x in zip(Y, q, strict=True)) for t in range(16)]
    J = []
    for j in range(1, len(q)):
        L = F[0][Y[0]] * q[j] - F[0][Y[j]] * q[0]
        J.append(
            [
                u[0] * (x[0] * q[j] - x[j] * q[0]) - L * a
                for x, a in zip(H, col, strict=True)
            ]
        )
    return [T, h], J


def cover(A, z, M, nz):
    r = board(A, z, nz)
    if r is None:
        return
    T = r[0]
    W = [(T[b], -T[a]) for a, b in A]
    left = sorted(set(range(1, 16)) - set(sum(A, ())))
    for Y, q in M.items():
        assert q
        B, G = inherited(r, z, Y, q)

        def test(X, B=B, G=G):
            return scalar(
                [[v[x] for x in X] for v in B], [[v[x] for x in X] for v in G], nz
            )

        ok = {}
        for A0 in combinations((4, 8, 12), 2):
            w = test(A0)
            if w is None or w and not disjoint(A + (A0,), W + [w], nz):
                continue
            L = [x for x in left if x not in A0]
            rights = [
                X for X in combinations(L, 3) if ok.setdefault(X, test(X)) is not None
            ]
            words = set(rights)
            for D, E in combinations(rights, 2):
                if set(D).isdisjoint(E):
                    S = tuple(sorted(set(L) - set(D) - set(E)))
                    if S > E and S in words:
                        yield Y, q, A0, w, (D, E, S), [ok[g] for g in (D, E, S)]


def conic(L, V, nz):
    from ._singlecell import cross

    assert len(V) == 3 and len(L) == 5
    U = [tuple(v[t] for v in V) for t in L]
    p = next((x for x in U if any(map(nz, x))), None)
    if p is None:
        return True
    D = [cross(p, x) for x in U]
    z = next((x for x in D if any(map(nz, x))), None)
    if z is None:
        return sum(any(map(nz, x)) for x in U) >= 4
    if any(nz(sum(a * b for a, b in zip(z, x, strict=True))) for x in U):
        return False
    return all(any(map(nz, cross(x, y))) for x, y in combinations(U, 2))


def eight(A, z, M, nz):
    r = board(A, z, nz)
    if r is None:
        return
    T = r[0]
    W = [(T[b], -T[a]) for a, b in A]
    left = sorted(set(range(1, 16)) - set(sum(A, ())))
    two = [Y for Y in M if len(Y) == 2]
    three = [Y for Y in M if len(Y) == 3]
    for Y, B, C in combinations(two + three, 3):
        assert len(Y + B + C) > 8 or len(set(Y + B + C)) < len(Y + B + C)
    for Y, Z in combinations(two, 2):
        if not set(Y).isdisjoint(Z):
            continue
        Q = [(1, 2), Y, Z]
        if not disjoint(Q, [(z, 1 - z), M[Y], M[Z]], nz):
            continue
        ([_d, v], g), ([_e, w], h) = [inherited(r, z, U, M[U]) for U in (Y, Z)]
        V = [T, v, w]

        def terms(X, V=V, g=g, h=h):
            return [[a[x] for x in X] for a in V], [[a[x] for x in X] for a in g + h]

        # With three opposite pairs each original row pair sees at least two.
        # Thus a third row pair is needed and the final scalar has size four.
        for A0 in combinations((4, 8, 12), 2):
            w0 = scalar(*terms(A0), nz)
            if w0 is None or w0 and not disjoint(A + (A0,), W + [w0], nz):
                continue
            L = [x for x in left if x not in A0]
            for X in combinations(L, 4):
                B, D = terms(X)
                if any(any(map(nz, a)) for a in D):
                    weights = scalar(B, D, nz)
                    if weights is None:
                        continue
                N = tuple(x for x in L if x not in X)
                if conic(N, V, nz):
                    yield Y, Z, A0, X
