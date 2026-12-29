"""Two nonorthogonal pairs at an installed pivot with both singleton readings."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations, permutations, product

from sympy import ZZ
from sympy.polys.rings import ring


def dot(x, y):
    return (x & y).bit_count() & 1


def sign(x, y):
    return 1 - 2 * dot(x, y)


def links(a, b, t):
    za, zb = t(a), t(b)
    return list(
        zip(
            (zb * dot(a, y) - za * dot(b, y) for y in range(16)),
            (za * sign(a, y) + zb * sign(b, y) for y in range(16)),
            strict=True,
        )
    )


def socket(edges, c, d=1):
    def t(x):
        return c * dot(x, 1) + (d - c) * dot(x, 2)

    T = [t(x) for x in range(16)]
    u = []
    V, F = [], []
    for a, b in edges:
        assert (a & 3) != (b & 3)
        v, r = zip(*links(a, b, t), strict=True)
        V.append(v)
        F.append(r)
        u.append(r[1] * (d - c) - r[2] * c)
        assert u[-1] ** 2 == ((T[a] - T[b]) * d) ** 2
    f = [
        [u[0] * b - u[i] * a for a, b in zip(F[0], F[i], strict=True)]
        for i in range(1, len(V))
    ]
    return T, u, V, F, f


@cache
def group():
    T = []
    for a, b in permutations((4, 8, 12), 2):
        for i, j in product(range(0, 16, 4), repeat=2):
            for l, r in [(1, 2), (2, 1)]:
                L = (i + l, j + r, a, b)
                T.append(
                    tuple(
                        (L[0] if x & 1 else 0)
                        ^ (L[1] if x & 2 else 0)
                        ^ (L[2] if x & 4 else 0)
                        ^ (L[3] if x & 8 else 0)
                        for x in range(16)
                    )
                )
    assert len(set(T)) == 192
    return T


def apply(M, A):
    return tuple(sorted(tuple(sorted((M[x], M[z]))) for x, z in A))


@cache
def layouts(p):
    candidates = [
        (x, z) for x, z in combinations(range(1, 16), 2) if 0 < (x & 3) != (z & 3) > 0
    ]
    assert len(candidates) == 48
    todo = {A for A in combinations(candidates, p) if len(set(sum(A, ()))) == 2 * p}
    data = {}
    for A in sorted(todo):
        if A not in todo:
            continue
        X = {apply(M, A) for M in group()}
        assert X <= todo
        todo -= X
        data[A] = len(X)
    assert not todo
    return data


R, c = ring("c", ZZ)


@cache
def roots(p):
    return frozenset(
        Q(-int(f.get((0,), 0)), int(f[(1,)]))
        for f, _ in p.factor_list()[1]
        if f.degree() == 1
    )


class Exceptions:
    """Every branch differing from symbolic execution meets a recorded zero."""

    def __init__(self):
        self.special = set()
        self.degree = 0

    def __call__(self, p):
        if p and not isinstance(p, int):
            self.special.update(roots(p))
            self.degree = max(self.degree, int(p.degree()))
        return bool(p)


def cross(A, B):
    a, b, c = A
    d, e, f = B
    return (b * f - c * e, c * d - a * f, a * e - b * d)


def independent(U, V, nz):
    return any(
        nz(a * y - b * x) for (a, b), (x, y) in combinations(zip(U, V, strict=True), 2)
    )


def scalar(V, F, nz):
    """Return possible projective weights, empty for an unresolved family, None for no."""
    q = next((x for x in F if any(map(nz, x))), None)
    if q is None:
        if len(V[0]) == 2:
            q = next(((b, -a) for a, b in V if nz(a) or nz(b)), None)
        else:
            assert len(V[0]) == 3
            q = next(
                (
                    t
                    for x, y in combinations(V, 2)
                    for t in (cross(x, y),)
                    if any(map(nz, t))
                ),
                None,
            )
    if q is None:
        for x in V:
            if all(not nz(a - x[0]) for a in x) and nz(x[0]):
                return None
            if sum(map(nz, x)) == 1:
                return None
        return ()
    if not all(map(nz, q)) or not nz(sum(q)):
        return None
    if any(nz(sum(a * b for a, b in zip(w, q, strict=True))) for w in V):
        return None
    if any(independent(w, q, nz) for w in F):
        return None
    return tuple(q)


def disjoint(edges, weights, nz):
    for (a, p), (b, q) in combinations(zip(edges, weights, strict=True), 2):
        if a[0] ^ a[1] == b[0] ^ b[1] and (
            not nz(p[0] * q[1] - p[1] * q[0]) or not nz(p[0] * q[0] - p[1] * q[1])
        ):
            return False
    return True


def board(A, z, nz):
    T, u, V, F, f = socket(A, z)
    if not all(map(nz, u)):
        return
    if not disjoint(A, [(T[b], -T[a]) for a, b in A], nz):
        return
    return T, u, V, F, f


def viable(r, z, Y, nz):
    if r is None:
        return
    _, _, V, _, f = r
    v = [[h[y] for y in Y] for h in V]
    g = [[h[y] for y in Y] for h in f]
    q = scalar(v, g, nz)
    if q and len(q) == 2 and not disjoint(((1, 2), Y), ((z, 1 - z), q), nz):
        return
    return q


def outside(A, z, nz):
    r = board(A, z, nz)
    if r is None:
        return {}
    left = {}
    for l in (2, 3):
        for Y in combinations(range(3, 16), l):
            q = viable(r, z, Y, nz)
            if q is not None:
                left[Y] = q
    return left
