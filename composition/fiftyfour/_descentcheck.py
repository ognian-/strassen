"""Exact expression checks shared by the geometric panels."""

import sympy as sp


def equal(u, v):
    assert sp.cancel(sp.expand(u - v)) == 0, (u, v)


def coeffs(p, v):
    return [str(x) for x in reversed(sp.Poly(p, v).all_coeffs())]
