"""Two ramified changes of the moving point, with the same three degree-two maps."""

import sympy as sp

from ._descentcheck import coeffs, equal


def run(times, inputs):
    z, d, u, T = sp.symbols("z d u T")
    f = z**6 + (d + 2) * z**3 + 1
    cubic = 1 - 6 * u + 9 * u**2 + d * u**3
    # Degree of U as a function of z is two. The involution z -> 1/z
    # leaves U and V invariant and gives precisely the two preimages.
    U = z / (z + 1) ** 2
    equal(cubic.subs(u, U), f / (z + 1) ** 6)
    equal(U.subs(z, 1 / z), U)
    equal(z ** (-3) / (1 / z + 1) ** 3, 1 / (1 + z) ** 3)
    equal(sp.diff(U, z), (1 - z) / (z + 1) ** 3)
    equal(sp.discriminant(cubic, u), -27 * d * (d + 4))
    # Three image points have sum zero. Use Y on the cover as an
    # indeterminate, cancelling the common factor Y in collinearity.
    triples = sp.Matrix(
        [
            [1, (T**j * z) / (T**j * z + 1) ** 2, 1 / (T**j * z + 1) ** 3]
            for j in range(3)
        ]
    )
    numerator = sp.cancel(triples.det()).as_numer_denom()[0]
    assert sp.rem(numerator, T**2 + T + 1, T) == 0
    M = sp.Matrix([[2, -1], [-1, 2]])
    assert M.det() == 3 and M * sp.Matrix([1, 2]) == sp.Matrix([0, 3])
    # At z=-1 the single rational function trivializing the line
    # takes one common value, including on both choices of sign of Y.
    H = (z + T**2) / (z + T)
    v = H.subs(z, -1)
    assert sp.rem(sp.cancel(v - (T + 1)).as_numer_denom()[0], T**2 + T + 1, T) == 0
    # The square lattice member. Depress the cubic by X=dU+3.
    A = -6 * d - 27
    B = d * d + 18 * d + 54
    X = d * u + 3
    equal(d * d * cubic, X**3 + A * X + B)
    D = -9 + 3 * sp.sqrt(3)
    equal(B.subs(d, D), 0)
    assert A.subs(d, D) != 0
    x = (D + 12) / 4
    x2 = sp.simplify((x * x - A.subs(d, D)) ** 2 / (4 * x * (x * x + A.subs(d, D))))
    equal(x2, (2955 + 1947 * sp.sqrt(3)) / 16)

    # Twice the 2-adic valuation, using the norm in the unique place.
    def val(c):
        p, q = sp.fraction(
            sp.cancel(sp.expand(c * c.xreplace({sp.sqrt(3): -sp.sqrt(3)})))
        )

        def count(n):
            n = abs(int(n))
            assert n > 0
            return (n & -n).bit_length() - 1

        return count(p) - count(q)

    assert [val(x), val(x2), val(A.subs(d, D))] == [-3, -7, 0]
    # Check the degree condition on h=r*p0 + m*p1 in each of two
    # equivalent forms. Pushing forward the difference of the two
    # line classes gives 2c+mt and -c-2mt.
    r, m = sp.symbols("r m")

    def deg(i, j):
        return 2 * (i * i - i * j + j * j)

    equal(deg(r + 1, m) - deg(r, m), 2 * (2 * r + 1 - m))
    return {
        "cover": coeffs(f, z),
        "cubic": coeffs(cubic, u),
        "gram": [list(map(int, k)) for k in M.tolist()],
        "split_value": "1+omega",
        "target": [str(A), str(B)],
        "non_torsion": [str(x), str(x2)],
        "twice_valuations": [val(x), val(x2), val(A.subs(d, D))],
        "trace_coefficients": [2, -1, 1],
    }
