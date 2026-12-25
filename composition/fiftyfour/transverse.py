"""Vary two affine slices independently. Compute shared coefficient spaces."""

from itertools import product

import sympy as sp

from .. import jones_degree as jd
from .mutations import expand


def rows(values, sub):
    p = [sp.Poly(q.xreplace(sub), *jd.INPUTS) for q in values]
    terms = {z for f in p for z in f.monoms() if sum(z) > 1}
    full = sp.Matrix([[f.coeff_monomial(z) for f in p] for z in sorted(terms)])
    return full.rref()[0][: full.rank(), :]


def profiles(name):
    _, letters, values = expand(name)
    zero = dict.fromkeys(jd.INPUTS, 0)
    u, d, y = jd.u, jd.d, jd.y
    left = {}
    right = {}
    for alpha, beta, rho, sigma in product((1, 3), (1, 4), (0, 3), (0, 2)):
        sub = {**zero, u: u, d: d, y: alpha * u + beta * d, jd.a: rho, jd.r: sigma}
        left[alpha, beta, rho, sigma] = rows(values, sub)
    for gamma, delta in product((0, 1, 2, 7), (0, 3)):
        sub = {
            **zero,
            **{v: v for v in jd.INPUTS if str(v) in "abelnprsty"},
            u: gamma,
            d: delta,
        }
        right[gamma, delta] = rows(values, sub)
    groups = {}
    for (a, b, r, s), x in left.items():
        for (c, d), y in right.items():
            shared = x.rows + y.rows - x.col_join(y).rank()
            add = int(s != 0)
            general = int(c != 1)
            line = int(c == 0)
            expected = {
                "old": 1 + add + line,
                "aa": 2 + add,
                "tt": 3 + add + general,
                "uu": 2 + add + general,
                "cubic": 1 + add,
                "quartic": add,
            }
            assert shared == expected[name], (name, a, b, r, s, c, d, shared)
            key = add, ("zero" if not c else "one" if c == 1 else "other")
            row = [int(x.rows), int(y.rows), int(shared)]
            assert groups.setdefault(key, row) == row
    return {
        "columns": letters,
        "samples": len(left) * len(right),
        "groups": [[i, z, *w] for (i, z), w in sorted(groups.items())],
    }


def run(times, inputs):
    return {
        name: profiles(name) for name in ("old", "aa", "tt", "uu", "cubic", "quartic")
    }
