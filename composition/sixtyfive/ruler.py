"""LXV. Fourier triangles, exact lifted frames, exceptional secants."""

from itertools import combinations

import sympy as sp

from ._write import emit


def Q(X):
    return X[1] ** 2 - X[0] * X[2]


def B(X, Y):
    return X[1] * Y[1] - (X[0] * Y[2] + X[2] * Y[0]) / 2


def check(sec):
    assert sp.cancel(sec) == 0


def opposite():
    u, v = sp.symbols("u v")
    U = (u * u * v - 2 * u * u + v) / (u * u - 2 * v + 1)
    V = U.xreplace({u: v, v: u})
    a = (v - 1) / ((u - v) * (u + 1))
    check(a * (u - 1) * (u - U) - 1 - U)
    F = (V + 1) * (U - u) * (U + 1) + (1 - u) * (U - V) * (U - 1)
    target = (
        8
        * (u - 1) ** 2
        * (u - v)
        * (u + v)
        * (u**2 - v)
        * (v - 1)
        / ((2 * u - v**2 - 1) * (u**2 - 2 * v + 1) ** 2)
    )
    check(F - target)
    h = (u * u + u + 2) / (u + 3)
    check(
        (2 * (u - 1) * h**2 - (h - u) * (h + 1)) * (u + 3) ** 2
        - 2 * (u - 1) * (u * u + 3) * (u * u + 2 * u + 3)
    )
    check((4 * h - (u - 1) * (1 - h)) - (u * u + 3))
    b = sp.Symbol("b")
    d = (-b * b / u - b) / ((u + b * b / u) * (u + b))
    v0 = sp.Matrix([u * u + 3 * b * b, -b * (u - b) ** 2, b * b * (3 * u * u + b * b)])
    w = 2 * b * d * sp.Matrix([1, u, u * u]) - sp.Matrix([1, -b, b * b])
    for z in v0.cross(w):
        check(z)
    z = sp.sqrt(-3)
    L = []
    for t in (z, -z):
        b = -(3 * t**2 + 1) / (t + 1) ** 2
        u = t * b
        L.append([sp.expand(v).simplify() for v in (u, -b / t, b, -b)])
    return str(sp.factor(target)), [[str(y) for y in z] for z in L]


def examples():
    # The character identities hold over the cyclotomic extension.
    w = (-1 + sp.sqrt(-3)) / 2
    M = sp.Matrix([0, 1, 0])

    def normal(t):
        return sp.expand(t).simplify()

    def clip(v):
        return v.applyfunc(normal)

    def null(t):
        assert normal(t) == 0

    def equal(X, Y):
        assert all(normal(x) == 0 for x in X - Y)

    def prove(o, x, y, a, b, c):
        assert normal(sp.Matrix.hstack(o, x, y).det()) != 0
        null(Q(o))
        null(B(x, y))
        null(2 * B(o, x) + Q(y))
        null(2 * B(o, y) + Q(x))
        equal(M, a * o + b * x + c * y)
        v = [clip((o + w**i * x + w ** ((-i) % 3) * y) / 3) for i in range(3)] + [-o]
        roots = [normal(t[1] / t[0]) for t in v]
        assert all(t[0] != 0 for t in v) and all(
            normal(roots[i] - roots[j]) != 0 for i, j in combinations(range(4), 2)
        )
        A = [a + b * w ** ((-i) % 3) + c * w**i for i in range(3)] + [0]
        Z = []
        for i in range(3):
            j, k = [z for z in range(3) if z != i]
            X = clip(M + (A[j] - A[k]) * (v[k] - v[j]))
            equal(X, a * o + c * w ** ((-i) % 3) * x + b * w**i * y)
            Z.append(X)
        return [
            [str(r) for r in roots],
            [str(s) for s in (a, b, c)],
            [[str(s) for s in z] for z in Z],
        ]

    res = []
    for t in (
        (0, 1, 2, 3),
        (28, -7, 14, -14),
        (14, -14, 28, -7),
        (2, -5, sp.Rational(-10, 3), 0),
    ):
        v = [sp.Matrix([1, u, u * u]) / sp.prod(u - z for z in t if u != z) for u in t]
        A = [sp.sympify(u) * (u - sum(t)) for u in t]
        x = clip(v[0] + w * w * v[1] + w * v[2])
        y = clip(v[0] + w * v[1] + w * w * v[2])
        a, b, c = clip(sp.Matrix.hstack(-v[3], x, y).inv() * M)
        for i in range(3):
            null(A[i] - A[3] - a - b * w ** ((-i) % 3) - c * w**i)
        res.append(prove(-v[3], x, y, a, b, c))
    o = sp.Matrix([1, 1, 1])
    res.append(
        prove(
            o,
            M - o / 2,
            sp.Matrix([sp.sqrt(-2), 0, -sp.sqrt(-2)]),
            sp.Rational(1, 2),
            1,
            0,
        )
    )
    o = sp.Matrix([sp.sqrt(2) - 1, -1, sp.sqrt(2) + 1]) / 2
    res.append(prove(o, M, sp.Matrix([1, 0, -1]), 0, 1, 0))
    return res


def run():
    return {"secants": opposite(), "frames": examples()}


if __name__ == "__main__":
    emit(run)
