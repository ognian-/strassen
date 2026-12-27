"""Quartic alternatives, transverse homogeneous coefficients and integral constraints."""

import sympy as sp


def divisibility(u, l, power, den=4):
    # For A^2 S^power D^den or S D^2, D=R/(8 d u^8 L).
    return [1, max(0, 8 - power * u // den), max(0, 1 - power * l // den)]


def run(times, inputs):
    z, e, y, u, d, L, a, c = sp.symbols("z e y u d L a c")
    r0, r1, r2, s0, s1, s2 = sp.symbols("H_e H_y H_2 K_e K_y K_2")
    m, n = sp.symbols("M N")
    forms = []
    for h, k, U, V in [(u**4, L**2, 4, 0), (u**3 * L, u**2, 3, 1)]:
        H1 = r0 * e + r1 * y
        K1 = s0 * e + s1 * y
        actual = sp.Poly((h + H1 * z + r2 * z**2) ** 2 * (k + K1 * z + s2 * z**2), z)
        first = 2 * k * h * H1 + h**2 * K1
        second = k * (H1**2 + 2 * h * r2) + 2 * h * H1 * K1 + h**2 * s2
        scaled = sp.expand(u**8 * L**2 + first * z + second * z**2)
        assert all(sp.expand(actual.nth(i) - scaled.coeff(z, i)) == 0 for i in range(3))
        rows = []
        for du, dl in [(0, 0), (1, 0), (0, 1)]:
            p, q = U + du, V + dl
            requirements = [
                divisibility(p, q, 1),
                divisibility(p, q, 1, 2),
                divisibility(p, q, 3),
            ]
            rows.append([du, dl, requirements])
        forms.append([str(h), str(k), str(first), str(second), rows])
    # Exact coefficients of the branch equation through second order,
    # including the -2a u^6 correction in the next homogeneous degree.
    value = ((u**4 - a * u**2 * z + a * z**3) ** 2 - z**8) * (
        L + 4 * d * (m * z + n * z**2)
    ) ** 2 + z**10
    q = sp.Poly(value, z)
    assert sp.expand(q.nth(1) - (8 * d * u**8 * L * m - 2 * a * u**6 * L**2)) == 0
    assert (
        sp.expand(
            q.nth(2)
            - (
                8 * d * u**8 * L * n
                + 16 * d**2 * u**8 * m**2
                - 16 * a * d * u**6 * L * m
                + a**2 * u**4 * L**2
            )
        )
        == 0
    )
    # Degree four readout 7 forces a pole if c and the shift are both nonzero.
    for den in [u, u**2, u * L]:
        assert sp.denom(sp.cancel(a**2 * c**3 / den)) == den
    return {"forms": forms, "branch": [str(q.nth(i)) for i in range(3)]}
