"""Exact rational ideal test over each unresolved gauge orbit."""

from functools import cache

from sympy import QQ, ZZ, Symbol, groebner
from sympy.polys.rings import ring

from ..fiftyseven._magnitudes import equations
from ..fortyseven.common import get

REQUIRES = ("calibrations_cells", "calibrations_classes")


@cache
def domain(dim):
    return ring(",".join("abcdef"[: dim - 1]), ZZ)


@cache
def factors(p):
    return frozenset(f for f, k in p.factor_list()[1])


def lift(n, w, dim):
    R, *gens = domain(dim)
    eq, avoid, _, _, _, anchor = equations(n, w, R, gens)
    assert anchor
    bad = frozenset(f for p in avoid for f in factors(p))
    system = set()
    for f in eq:
        if f:
            p = R.one
            for t in factors(f) - bad:
                p *= t
            if p == R.one:
                return ["unit"]
            system.add(p.as_expr())
    h = Symbol("H")
    order = sorted(system, key=str)
    for saturated in (False, True):
        extras = []
        if saturated:
            v = R.one
            for t in bad:
                v *= t
            extras = [h * v.as_expr() - 1]
        G = groebner(order + extras, h, *R.symbols, domain=QQ)
        if list(G) == [1]:
            return ["empty", saturated]
        for g in G:
            if len(g.free_symbols) == 1 and not g.as_poly().ground_roots():
                return ["irrational", str(g)]
    c = R.symbols[2]
    fixed = [
        g
        for g in G
        if g.free_symbols == {c} and set(g.as_poly().ground_roots()) == {-1}
    ]
    assert fixed
    b = R.symbols[1]
    fatal = b**2 - 4 * b - 1
    assert fatal in [g.subs(c, -1) for g in G] and not fatal.as_poly().ground_roots()
    return ["two steps", list(map(str, G)), str(fatal)]


def run(times, inputs):
    result = []
    for z, (n, grp) in zip(
        get("calibrations_cells", inputs),
        get("calibrations_classes", inputs),
        strict=True,
    ):
        assert n == z["rows"]
        rows = []
        for members in grp:
            i = members[0]
            w, _, _, dim = z["lists"][i]
            rows.append([i, len(members), *lift(n, w, dim)])
        result.append([n, rows])
    factors.cache_clear()
    domain.cache_clear()
    return result
