"""Lift each five-cell sign representative to the actual scalar equations."""

import json
from collections import Counter

from sympy import QQ, Symbol, groebner

from ..fiftyeight.calibrations_lifts import domain, factors, lift
from ..fiftyseven._magnitudes import equations

REQUIRES = ("cells",)
# These are the three classes at which the lexicographic pilot stopped.
HARD = {70, 126, 129}


def short_first(w, d):
    R, *gens = domain(d)
    eq, avoid, _, _, _, anchor = equations(5, w, R, gens)
    assert anchor
    bad = frozenset(f for p in avoid for f in factors(p))
    system = set()
    for f in eq:
        if f:
            p = R.one
            for t in factors(f) - bad:
                p *= t
            system.add(p.as_expr())
    h = Symbol("H")
    order = sorted(system, key=str)
    v = R.one
    for t in bad:
        v *= t
    g = groebner(order, h, *R.symbols, domain=QQ, order="grevlex")
    assert list(g) != [1]
    h_relation = h * v.as_expr() - 1
    # Invert the factors separately in order to distinguish a denominator
    # problem from the failure of one original row weight.
    G = groebner(order + [h_relation], h, *R.symbols, domain=QQ, order="grevlex")
    assert list(G) == [1]
    details = []
    for t in sorted(bad, key=str):
        extras = h * t.as_expr() - 1
        g1 = groebner(order + [extras], h, *R.symbols, domain=QQ, order="grevlex")
        if list(g1) == [1]:
            details.append(str(t))
    return ["empty", True, details]


def run(times=None, inputs=None):
    panels = json.loads((inputs / "cells.json").read_text())
    out = []
    for z in panels:
        n = z["n"]
        results = []
        for i, (d, group) in enumerate(z["classes"]):
            w = group[0]
            r = short_first(w, d) if n == 5 and i in HARD else lift(n, w, d)
            assert r[0] in {"unit", "empty", "irrational"}
            results.append([i, len(group), *r])
        out.append(
            {
                "rows": n,
                "outcomes": dict(Counter(v[2] for v in results)),
                "classes": results,
            }
        )
    factors.cache_clear()
    domain.cache_clear()
    return out
