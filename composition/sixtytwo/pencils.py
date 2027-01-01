"""Recover a base change on an elliptic K3 from local widths, then test global transport."""

from itertools import product

import sympy as sp

from ._write import emit


def ellipse():
    t = sp.Symbol("t")
    a = t**2 + 13 * t + 49
    b = t**2 + 5 * t + 1
    c = t**2 - 49
    d = t**4 + 14 * t**3 + 63 * t**2 + 70 * t - 7
    f = -27 * a * b * c**2
    g = 54 * a * d * c**3
    disc = sp.factor(-16 * (4 * f**3 + 27 * g**2))
    j = sp.cancel(-16 * 1728 * 4 * f**3 / disc)
    assert sp.cancel(j - a * b**3 / t) == 0
    assert sp.cancel(disc / (t * a**2 * c**6)) == 16 * 4 * 27**3 * 1728
    assert (sp.degree(f), sp.degree(g), sp.degree(disc)) == (8, 12, 17)
    assert sp.Poly(t * a * c).sqf_part() == sp.Poly(t * a * c)
    assert sp.gcd(t * a * c, b * d) == 1
    # Match the unordered multiplicative and starred pairs before checking II.
    options = []
    for exchange, sign in product((False, True), (1, -1)):
        z = sign * (49 / t if exchange else t)
        image = sp.cancel(a.subs(t, z)).as_numer_denom()[0]
        ok = sp.rem(image, a, t) == 0
        ratio = sp.cancel(j.subs(t, z) / j)
        options.append(
            {
                "change": str(z),
                "additive_pair": ok,
                "width_classes": [7, 7] if exchange else [1, 1],
                "same_j": ratio == 1,
            }
        )
    assert [(o["change"], o["same_j"]) for o in options if o["additive_pair"]] == [
        ("t", True),
        ("49/t", False),
    ]
    return {"discriminant": str(disc), "j": str(j), "candidates": options}


def kernel(left, right):
    x = sp.symbols("a b c d")
    matrix = sp.Matrix(2, 2, x)
    constraints = [
        u for a, b in zip(left, right, strict=True) for u in (matrix * a - b * matrix)
    ]
    return sp.Matrix(len(constraints), 1, constraints).jacobian(x).nullspace()


def chart():
    # Two positive twists with widths 1,7. Fix the base loops and their orientations.
    u = sp.Matrix([[1, 1], [0, 1]])
    v = sp.Matrix([[1, 0], [-1, 1]])
    g = sp.diag(7, 1)
    first = [u, v**7]
    second = [u**7, v]
    assert all(g * a == b * g for a, b in zip(first, second, strict=True))
    assert kernel(first, second) == [sp.Matrix([7, 0, 0, 1])]
    # Two complete based tuples, with all positive letters except closing caps.
    # A pure re-marking of the second pair of loops preserves each local class.
    left = first + list(reversed([u.inv(), v**-7])) + first + [v**-7, u.inv()]
    right = [g * a * g.inv() for a in left]
    twist = u**7
    altered = right[:4] + [twist * a * twist.inv() for a in right[4:]]
    for loop in [left, right, altered]:
        assert sp.prod(loop) == sp.eye(2)
        assert all(m.det() == 1 and m.trace() == 2 for m in loop)
    dims = [[len(kernel(left[:k], r[:k])) for k in range(9)] for r in (right, altered)]
    assert dims == [[4, 2, 1, 1, 1, 1, 1, 1, 1], [4, 2, 1, 1, 1, 1, 0, 0, 0]]
    return {
        "prefix_dimensions": dims,
        "intertwiner": [[7, 0], [0, 1]],
        "changed": [[[int(x) for x in row] for row in a.tolist()] for a in altered],
    }


def run():
    return {"geometric": ellipse(), "local_system_control": chart()}


if __name__ == "__main__":
    emit(run)
