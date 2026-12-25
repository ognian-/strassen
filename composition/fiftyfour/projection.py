"""Jones graph. Include the independent input n in the finite projection."""

from fractions import Fraction as Q
from itertools import product

import sympy as sp

from .. import jones_degree as jd


def run(times, inputs):
    a, e, r, n, d, u, y = jd.a, jd.e, jd.r, jd.n, jd.d, jd.u, jd.y
    A, B, C, X, J, L, T = sp.symbols("alpha gamma eta xi j Y t")
    axes = {a, e, r, n, d, u, y}
    sl = {v: 0 for v in jd.INPUTS if v not in axes}
    raw = [jd.ORIGINAL[i - 1].xreplace(sl) for i in [5, 7, 11]]
    shifts = {e: a + A, d: y + B, u: y + C}
    q5, q7, q11 = (f.xreplace(shifts) for f in raw)
    assert sp.Poly(q5 - a**6, a, y).total_degree() < 6
    assert sp.Poly(q11 - 16 * y**12, a, y).total_degree() < 12
    assert q7 == 16 * r**2 * y**4 * (a**2 - 1) + 1 - (y + C) ** 2
    # Leading equation on a branch with y bounded, n=t*xi free.
    grows = {n: T * X, B: T * B, C: T * C, y: L, a: T * J}
    top = sp.Poly(q11.xreplace(grows), T)
    assert top.degree() == 10
    k = C**8 * (X + 4 * B * L) ** 2
    assert sp.expand(top.LC() - k) == 0
    assert sp.gcd(A**2, C**8 * B**2) == 1
    assert sp.gcd(B, X) == 1 and sp.gcd(C, X + 4 * B * J) == 1
    for f in (q5, q7, q11):
        assert sp.Poly(f, a, y).total_degree() in [6, 8, 12]

    # Exponent of P=y^k(a^2-1), in the three possible regions.
    orders = []
    for m, h in [(5, 8), (5, 9), (4, 9), (4, 10)]:
        power = 6 - m
        yes = Q(h - 10, 2)
        assert power > 0 and yes <= 0
        # The second and third rows use a=O(sqrt(t)) and a=Theta(t).
        for original_n in [True, False]:
            g = max(0, yes) if original_n else yes
            vals = (m - 6 + power, 1 + power * g, 2 + power * g)
            orders.append([m, h, power, original_n, *map(str, vals)])
            if (m, h) == (5, 8) and not original_n:
                assert vals[:2] == (0, 0)
    # A quartic coordinate removed from a quartic readout of degree ten.
    # H_4^2 times a quadratic can only split eta^8 times l^2 in two ways.
    splits = []
    for i, j in product(range(5), repeat=2):
        if i + j == 4 and i * 2 <= 8 and j * 2 <= 2:
            splits.append([[i, j], [8 - 2 * i, 2 - 2 * j]])
    assert splits == [[[3, 1], [2, 0]], [[4, 0], [0, 2]]]
    # Check every monomial bidegree with occurrence count s after substitution.
    terms = {}
    for f in (2, 3, 4):
        rows = [[s, m, f * s + m] for s in range(5) for m in range(5 - s)]
        assert max(t[-1] for t in rows if t[0] <= 1) == 3 + f
        if f == 4:
            assert [v[:2] for v in rows if v[-1] == 10] == [[2, 2]]
        terms[str(f)] = rows
    return {
        "readouts": [str(q) for q in raw],
        "projection": [str(q) for q in [q5, q7, q11]],
        "leading": str(k),
        "degrees": [6, 12],
        "columns": ["7", "11", "power", "free_n", "large_y", "small_a", "large_a"],
        "bounds": orders,
        "elimination": terms,
        "terminal_splits": splits,
    }
