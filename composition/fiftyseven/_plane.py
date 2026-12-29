"""Rational points cut out by small collections of bivariate conditions."""

from functools import cache
from itertools import combinations

from sympy import ZZ
from sympy.polys.rings import ring

from ._singlecell import R, c, dot, links, roots, scalar

S, x, y = ring("x,y", ZZ)


def build(a, b, c=x, d=y):
    P = ((1, 2 + a), (4, 8 + 4 * b))
    Qs = ((1, 2), (4, 8))
    f = []
    v = []
    matrix = []
    for (u, w), var, (i, j) in zip(P, (c, d), Qs, strict=True):

        def det(z, t=var, i=i, j=j):
            return t * dot(z, i) + (1 - t) * dot(z, j)

        vv, r = zip(*links(u, w, det), strict=True)
        f.append(r)
        v.append(vv)
        matrix.append(
            [r[l] * (1 - s) - r[h] * s for s, (l, h) in zip((c, d), Qs, strict=True)]
        )
    (A, B), (C, D) = matrix
    g = [A * t - C * s for s, t in zip(*f, strict=True)]
    return A * D - B * C, g, v


@cache
def specialize(f, p):
    d = f.degree(y)
    return sum(
        (
            c**i * int(z) * p.numerator**j * p.denominator ** (d - j)
            for (i, j), z in f.items()
        ),
        R.zero,
    )


def factors(p):
    for f, _ in p.factor_list()[1]:
        if f.degree(x) == 0 and f.degree(y) > 1 or f.degree(y) == 0 and f.degree(x) > 1:
            continue
        yield f


@cache
def meet(f, g):
    assert f != g
    if not f.degree(x) and not g.degree(x):
        return frozenset()
    r = f.resultant(g)
    assert r
    points = set()
    for b in roots(r):
        F, G = specialize(f, b), specialize(g, b)
        assert F or G
        for a in roots(F or G):
            if all(not sum(int(h) * a**i for (i,), h in p.items()) for p in (F, G)):
                points.add((a, b))
    return frozenset(points)


def zeros(polys, bad):
    polys = [f for f in polys if f]
    if not polys:
        return None, None
    curves = [set(factors(p)) - bad for p in polys]
    if not all(curves):
        return set(), set()
    curves.sort(key=len)
    lines = set.intersection(*curves)
    points = set()
    for f in curves[0] - lines:
        G = next(o for o in curves if f not in o)
        for g in G:
            for a, b in meet(f, g):

                def eq(t, a=a, b=b):
                    return not sum(int(z) * a**i * b**j for (i, j), z in t.items())

                if all(eq(p) for p in polys) and not any(eq(p) for p in bad):
                    points.add((a, b))
    return lines, points


def explore(a, b):
    P, F, V = build(a, b)
    bad = {x, y, x - 1, y - 1}
    if not a:
        bad.add(2 * x - 1)
    if not b:
        bad.add(2 * y - 1)
    L = sorted(set(range(1, 16)) - {1, 2, 4, 8})
    bypoint = {}
    lines = []
    for Y in combinations(L, 3):
        W = [P] + [sum(F[u] * v[u] for u in Y) for v in V]
        G, Z = zeros(W, bad)
        assert G is not None
        lines.extend([Y, str(t)] for t in sorted(G, key=str))
        for s, t in Z:
            p, f, B = build(a, b, s, t)
            assert not p
            q = scalar([[g[u] for u in Y] for g in B], [[f[u] for u in Y]], bool)
            bypoint.setdefault((s, t), {})
            if q is not None:
                bypoint[s, t][Y] = q
    return lines, bypoint
