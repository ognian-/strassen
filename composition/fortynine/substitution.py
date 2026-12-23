"""Rational presentations keep their holes. Root branches live on a cover."""

from fractions import Fraction as F

import sympy as s

from ..retrospective.analytic import Graph, invert, mellin

z = s.symbols("z")


def compose(f, g):
    a, b, u = f
    c, d, v = g

    def pull(x):
        return s.together(x.subs(z, c / d)).as_numer_denom()[0]

    guard = s.Poly(v * pull(u), z).sqf_part().monic().as_expr()
    num, den = s.cancel((a / b).subs(z, c / d)).as_numer_denom()
    return s.expand(num), s.expand(den), guard


def run(times, inputs):
    f = (z * z - 4, z - 2, z - 2)
    g = (z - 2, z + 2, z + 2)
    h = (s.Integer(1), z, z)
    a = compose(compose(f, g), h)
    b = compose(f, compose(g, h))
    assert a == b
    u, v, w = a
    P = u / v
    roots = s.solve(w, z)
    assert set(roots) == {0, -s.Rational(1, 2), -s.Rational(1, 6)}
    readings = [[str(x), str(P.subs(z, x)), str(P.diff(z).subs(z, x))] for x in roots]
    charts = []
    for q in (2, 3, 4):
        for j in range(1, q + 1):
            shape = (F(j, q),)
            poly = {(0,): 1, (1,): 2, (3,): 3}
            t = mellin(poly, shape)
            assert invert(t, shape) == poly
            charts.append([q, j, list(map(str, (t[k] for k in sorted(t))))])
    # Compute the two branches of (3+2t)/(1+2t) at t^2=z.
    G = Graph()
    one = G.node("load", 1)

    def E(a, b):
        return G.node("E", a, b)

    def X(a):
        return E(a, one)

    def L(a):
        return E(one, X(E(one, a)))

    def diff(a, b):
        return E(L(a), X(b))

    def add(a, b):
        return diff(X(a), diff(diff(X(a), a), b))

    def mul(a, b):
        return X(add(L(a), L(b)))

    def recip(a):
        return X(diff(one, add(one, L(a))))

    # Use the positive branch chart directly on z>1, logz is computed in the graph.
    t = X(mul(G.node("load", 0.5), L(G.node("load", "z"))))
    two = add(one, one)
    m = mul(two, t)
    vals = [
        add(one, mul(two, recip(add(one, m)))),
        diff(one, mul(two, recip(diff(m, one)))),
    ]
    for j in range(2, 10):
        y = G.run({"z": j * j})
        for sign, i in zip((1, -1), vals):
            assert abs(y[i] - float(P.subs(z, j * sign))) < 1e-6
    return dict(
        composite=list(map(str, a)),
        holes=readings,
        charts=charts,
        common=G.measure(vals),
        separate=[G.measure([i]) for i in vals],
        characters=2,
    )
