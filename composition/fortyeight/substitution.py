"""Guarded composition in a pair of finite Mellin charts."""

from fractions import Fraction as Q
from math import factorial

from ..retrospective.analytic import Graph, evaluate, invert, mellin
from ..retrospective.moments import add, multiply


def eml():
    g = Graph()
    one = g.node("load", 1)

    def E(a, b):
        return g.node("E", a, b)

    def X(a):
        return E(a, one)

    def L(a):
        return E(one, X(E(one, a)))

    def S(a, b):
        return E(L(a), X(b))

    def A(a, b):
        return S(X(a), S(S(X(a), a), b))

    def P(a, b):
        return X(A(L(a), L(b)))

    def reciprocal(i):
        return X(S(one, S(X(one), S(S(X(one), one), L(i)))))

    z = g.node("load", "z")
    w = A(z, P(z, z))
    s = reciprocal(A(one, w))
    return g, A(s, P(P(s, s), s))


def run(times, inputs):
    # w=z+z². Outer s+s³ at s=(1+w)^-1.
    z = {(1,): 1}
    w = add(z, multiply(z, z))
    R = add({(0,): 1}, w)
    N = add(multiply(R, R), {(0,): 1})
    D = multiply(multiply(R, R), R)
    charts = []
    for p in (N, D):
        trans = mellin(p, (Q(1),))
        assert invert(trans, (Q(1),)) == p
        charts.append([[i, str(c)] for (i,), c in sorted(trans.items())])
    low, s = eml()
    for j in range(1, 17):
        t = Q(j, 16)
        u = 1 / (1 + t + t * t)
        assert evaluate(N, [t]) / evaluate(D, [t]) == u + u**3
        assert abs(low.run({"z": float(t)})[s] - u - u**3) < 1e-8
    for v in (0, -1):
        try:
            low.run({"z": v})
        except ValueError:
            continue
        raise AssertionError("missing domain guard")
    masks = [0, 1, 2, 4, 8]

    def row(i):
        return [(-1) ** ((i & j).bit_count()) for j in masks]

    import numpy as np

    A = np.array([row(i) for i in masks], dtype=int)
    assert round(np.linalg.det(A)) == 16
    assert all(r[1] * r[2] == r[1] + r[2] - 1 for r in A)
    return {
        "charts": charts,
        "grid": 16,
        "eml": low.measure([s]),
        "signs": masks,
        "readings": A.tolist(),
        "full": 16,
        "fox365": [[n, str(Q(-3, 16) ** n / factorial(n)), n] for n in range(1, 13)],
    }
