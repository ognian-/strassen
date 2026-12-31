"""Reduce the six-cell equations, eliminating forbidden zeros one by one."""

import json
from collections import Counter
from functools import cache
from math import prod

from sympy import QQ, ZZ, Symbol, groebner
from sympy.polys.rings import ring

from ..fiftyeight.calibrations_lifts import factors
from ..fiftyseven._magnitudes import equations

REQUIRES = ("six",)


@cache
def domain(d):
    assert 2 <= d <= 8
    return ring(",".join("abcdefg"[: d - 1]), ZZ)


def eliminate(n, d, w):
    R, *gens = domain(d)
    eq, avoid, *_ = equations(n, w, R, gens)
    bad = frozenset(f for v in avoid for f in factors(v))
    order = set()
    for p in eq:
        if not p:
            continue
        row = prod(factors(p) - bad, start=R.one)
        if row == 1:
            return ["unit"]
        order.add(row.as_expr())
    h = Symbol("h")
    G = groebner(sorted(order, key=str), *R.symbols, domain=QQ)
    if list(G) == [1]:
        return ["empty"]
    for p in sorted(bad, key=str):
        if not G.reduce(p.as_expr())[1]:
            return ["avoid", str(p)]
    for p in sorted(bad, key=str):
        G1 = groebner(list(G) + [p.as_expr() * h - 1], h, *R.symbols, domain=QQ)
        if list(G1) == [1]:
            return ["invert", str(p)]
        G = groebner([t for t in G1 if h not in t.free_symbols], *R.symbols, domain=QQ)
    return ["live", list(map(str, G))]


def run(times=None, inputs=None):
    panels = json.loads((inputs / "six.json").read_text())
    result = []
    for g in panels:
        n = g["n"]
        rows = []
        for i, (d, L) in enumerate(g["classes"]):
            s = eliminate(n, d, L[0])
            rows.append([i, len(L), *s])
        result.append(
            {"n": n, "outcomes": dict(Counter(z[2] for z in rows)), "classes": rows}
        )
    factors.cache_clear()
    domain.cache_clear()
    return result
