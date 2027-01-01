"""Polar coincidences and directrix exclusions before opening the cubic surface construction."""

import argparse
import json
from pathlib import Path

import sympy as s


def vertical():
    # Coordinates on the tritangent hyperplane after rescaling.
    t, X, z, r, w = s.symbols("t X z r w")
    F = t * X**2 - 3 * t**3 + 4 * t * t * z - 2 * z * z * r + r * r * t + w**3
    F0 = F.subs(w, 0)
    pts = [[0, s.I, 0, 1], [0, -s.I, 0, 1], [1, 0, 1, 1]]
    h = s.hessian(F0, (t, X, z, r))
    for u in pts:
        D = dict(zip((t, X, z, r), u, strict=True))
        assert not any(F0.diff(v).subs(D) for v in D)
        assert h.subs(D).rank() == 3
    a, b, c, v = s.symbols("a b c v")
    # Shift a,b,c to remove all terms of degree two on the three-point plane.
    T = {t: c, X: s.I * (a - b), z: c + v, r: a + b + c}
    S = s.expand(F.xreplace(T))
    S = s.expand(S.xreplace({a: a + v, b: b + v}))
    return {"singular": [list(map(str, k)) for k in pts], "normal": str(S)}


def directrix():
    x, b, v, t = s.symbols("x b v t")
    r = -s.Rational(4, 9) - s.Rational(7, 16) * x + b * x * x
    z = x + v * x**2
    c = 1 + 3 * r + z
    E = s.expand(3 * r**2 + 2 * z * c)
    E -= E.coeff(x, 4) * x**4
    Q = s.expand(E**2 + 4 * (c**2 * z + r**3) - t * z**4 / x**2)
    T = Q.coeff(x, 2) + t
    assert Q.coeff(x, 1) == Q.coeff(x, 0) == 0 and not T.has(t)
    Z = [
        s.together(Q.coeff(x, k).subs(t, T)).as_numer_denom()[0].expand()
        for k in range(3, 7)
    ]
    # Substitute the first equation without dividing out possible solutions.
    C, D = Z[0].coeff(b, 1), Z[0].subs(b, 0)
    assert Z[0] == s.expand(C * b + D)
    assert s.gcd(C, D) == 1
    polynomials = []
    for y in Z[1:]:
        m = s.degree(y, b)
        poly = s.expand(
            sum(y.coeff(b, k) * (-D) ** k * C ** (m - k) for k in range(m + 1))
        )
        polynomials.append(s.Poly(poly, v).primitive()[1])
    g = s.gcd(polynomials[0], polynomials[1])
    assert s.gcd(g, polynomials[2]).degree() == 0
    return {
        "system": list(map(str, Z)),
        "constant": str(T),
        "linear": [str(C), str(D)],
        "elimination": [list(map(int, p.all_coeffs())) for p in polynomials],
        "common": list(map(int, g.all_coeffs())),
    }


def run():
    return {"vertical": vertical(), "directrix": directrix()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", required=True, type=Path)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
