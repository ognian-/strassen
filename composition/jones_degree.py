"""Verify polynomial graph lifts of the fourteen Jones readings on a fixed k slice.

Run with SymPy. The parameter k is kept symbolic in every identity and has
degree zero in each reported count. No input values or witnesses are sought.
"""

import itertools
from string import ascii_lowercase

import sympy as sp

from .residuals import almost, constraints

INPUTS = sp.symbols(" ".join(ascii_lowercase))
a, b, c, d, e, f, g, h, i, j, k, ell, m, n, o, p, q, r, s, t, u, v, w, x, y, z = INPUTS
ORIGINAL = constraints(INPUTS)
T0 = n + 4 * d * y
COUNTS = {12: 0, 8: 1, 6: 2, 5: 3, 4: 5, 3: 7, 2: 16}


def lift(degree, slope=0):
    """Return ordered assignments and the fourteen readouts in their new variables."""
    if type(slope) is not int or slope < 0 or (slope and degree != 8):
        raise ValueError("the slope belongs to the one-auxiliary comparison")
    gates = {}
    F = list(ORIGINAL)

    def add(expr):
        symbol = sp.Symbol(f"v{len(gates) + 1}")
        gates[symbol] = expr
        return symbol

    if degree == 12:
        pass
    elif degree == 8:
        U = add(u**2 + slope * c) - slope * c
        F[10] = ((a + U * (U - a)) ** 2 - 1) * T0**2 + 1 - (x + c * u) ** 2
    elif degree == 6:
        R = add(r * y**2)
        V = add(u**2 * T0)
        F[6] = 16 * R**2 * (a**2 - 1) + 1 - u**2
        F[10] = (a * T0 + (u**2 - a) * V) ** 2 - T0**2 + 1 - (x + c * u) ** 2
    elif degree == 5:
        A = add(a**2)
        Y = add(y**2)
        D = add(a + u**4 - a * u**2 + A) - A
        F[4] = e**3 * (e + 2) * (A + 2 * a + 1) + 1 - o**2
        F[6] = 16 * r**2 * Y**2 * (A - 1) + 1 - u**2
        F[10] = (
            (D**2 - 1) * (n**2 + 8 * n * d * y + 16 * d**2 * Y) + 1 - (x + c * u) ** 2
        )
    elif degree == 4:
        E = add(e * (a + 1))
        R = add(r * y**2)
        U = add(u**2)
        T = add(T0)
        V = add(U * T)
        F[4] = e * (e + 2) * E**2 + 1 - o**2
        F[6] = 16 * R**2 * (a**2 - 1) + 1 - u**2
        F[10] = (a * T + (U - a) * V) ** 2 - T**2 + 1 - (x + c * u) ** 2
    elif degree in (2, 3):
        A = add(a**2)
        E = add(e**2)
        U = add(u**2)
        T = add(T0)
        if degree == 3:
            R = add(r * y**2)
            W = add(a * T + U**2 * T)
            H = add(a * U * T)
            F[4] = E * (E + 2 * e) * (A + 2 * a + 1) + 1 - o**2
            F[5] = (A - 1) * y**2 + 1 - x**2
            F[6] = 16 * R**2 * (A - 1) + 1 - U
            F[8] = (A - 1) * ell**2 + 1 - m**2
            F[10] = (W - H) ** 2 - T**2 + 1 - x**2 - 2 * x * c * u - c**2 * U
        else:
            B = add(E * (E + 2 * e))
            Y = add(y**2)
            R = add(r * Y)
            S = add(R**2)
            L = add(ell**2)
            V = add(U * T)
            W = add(a * T + U * V)
            H = add(a * V)
            J = add(c * u)
            Bn = add(b * n)
            Ap = add(a * p)
            P = add(p**2)
            F[4] = B * (A + 2 * a + 1) + 1 - o**2
            F[5] = (A - 1) * Y + 1 - x**2
            F[6] = 16 * S * (A - 1) + 1 - U
            F[8] = (A - 1) * L + 1 - m**2
            F[10] = (W - H) ** 2 - T**2 + 1 - (x + J) ** 2
            F[11] = p + ell * (a - n - 1) + Bn * (2 * a - n) + 2 * b * (a - n - 1) - m
            F[12] = q + y * (a - p - 1) + s * (2 * Ap + 2 * a - P - 2 * p - 2) - x
            F[13] = z + ell * (Ap - P) + t * (2 * Ap - P - 1) - p * m
    else:
        raise ValueError("unlisted degree")
    return gates, tuple(F)


def total_degree(expr):
    """Count all inputs and auxiliaries present, except the fixed parameter k."""
    variables = sorted(expr.free_symbols - {k}, key=str)
    return sp.Poly(expr, *variables, domain=sp.ZZ[k]).total_degree() if variables else 0


def verify(degree, slope=0):
    gates, F = lift(degree, slope)
    assert len(gates) == COUNTS[degree]
    expanded = {}
    for symbol, expr in gates.items():
        assert expr.free_symbols <= set(INPUTS) | expanded.keys()
        value = expr.xreplace(expanded)
        # One gate has a negative coefficient. Its expansion is a sum of
        # nonnegative terms by completing the square over the reals.
        if degree == 5 and len(expanded) == 2:
            assert sp.expand(4 * value - (4 * a + (2 * u**2 - a) ** 2 + 3 * a**2)) == 0
        else:
            assert all(t >= 0 for t in sp.Poly(expr).coeffs())
        expanded[symbol] = value
    for actual, expected in zip(F, ORIGINAL, strict=True):
        assert sp.expand(actual.xreplace(expanded) - expected) == 0
    equations = tuple(v - expr for v, expr in gates.items()) + F
    assert max(map(total_degree, equations)) == degree
    # Check the combined polynomial independently after collecting its terms.
    scalar = sp.expand(sum(row**2 for row in equations))
    assert total_degree(scalar) == 2 * degree
    return len(INPUTS) - 1 + len(gates), len(equations), degree, 2 * degree


def check_obstructions():
    """Check the coefficients used in the one-auxiliary and common-line proofs."""
    h = sp.Symbol("h")
    for label, top in [(7, 16 * r**2 * y**4 * a**2), (11, 16 * u**8 * d**2 * y**2)]:
        ray = {v: h * v for v in INPUTS if v != k}
        assert sp.Poly(ORIGINAL[label - 1].xreplace(ray), h).LC() == top

    # Successively set each velocity to zero after its higher coefficient forces it.
    A, E, Y, N, P, U = sp.symbols("A E Y N P U")
    directions = {a: A, ell: A, e: E, y: Y, n: N, b: N, p: P, s: P, u: U}
    for label, variable, power, coefficient in [
        (9, A, 4, A**4),
        (5, E, 4, (a + 1) ** 2 * E**4),
        (7, Y, 4, 16 * r**2 * (a**2 - 1) * Y**4),
        (12, N, 3, -(N**3)),
        (13, P, 3, -(P**3)),
        (11, U, 8, T0**2 * U**8),
    ]:
        line = {v: v + h * w for v, w in directions.items()}
        poly = sp.Poly(ORIGINAL[label - 1].xreplace(line), h)
        assert poly.degree() == power and sp.expand(poly.LC() - coefficient) == 0
        directions = {v: w for v, w in directions.items() if w != variable}
    assert not directions


def check_incidence(slope):
    """Consecutive input edits on the c line. Compare squared lengths exactly."""
    gates, _ = lift(8, slope)
    (expr,) = gates.values()
    base = dict(zip(INPUTS, almost(True)))
    vectors = []
    current, after, masks = set(), set(), set()
    for j in range(32):
        state = base | {c: j, u: 0}
        before = tuple(state.values())
        z_j = int(expr.xreplace(state))
        vectors.append(before + (z_j,))
        current.add(constraints(before))
        future = constraints(tuple((state | {u: 1}).values()))
        after.add(future)
        masks.add(tuple(map(bool, future)))
        assert future[10] == -j * (j + 2)
    assert (len(current), len(after), len(masks)) == (1, 32, 2)
    assert len({v[-1] for v in vectors}) == (32 if slope else 1)
    charges = [
        sum((x - y) ** 2 for x, y in zip(v, w, strict=True))
        for v, w in itertools.pairwise(vectors)
    ]
    # Every subgraph of this path is a forest.
    threshold = 1 + slope**2
    counts = [
        len(vectors) - sum(t <= b for t in charges) for b in (threshold - 1, threshold)
    ]
    assert counts == [32, 1]


if __name__ == "__main__":
    check_obstructions()
    print("coordinates  equations  maximum_degree  sum_of_squares_degree")
    for bound in COUNTS:
        print(*verify(bound))
    for slope in (0, 1, 17):
        assert verify(8, slope) == (26, 15, 8, 16)
        check_incidence(slope)
