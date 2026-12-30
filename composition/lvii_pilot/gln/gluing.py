"""The marked elliptic product, two degree-three covers and the tangent quartic.

Exact polynomial identities in characteristic zero and good-reduction certificates.
Coordinates for univariate polynomials in the output are in increasing degree.
"""

from itertools import combinations
from math import prod

from . import segre as sg
from .polar import chi


def equations(C, r):
    K = C - 1
    w = 1 - r
    return (
        r**3 - 6 * r**2 + 9 * r - 4 * K**2,
        r**3 - 3 * r**2 - 3 * K * r - K**2,
        2 * C * (C - 2) - 3 * C * (C - 2) * w - w**3,
        4 * C * (2 * C - 1) - 3 * C * w**2 - w**3,
        C * (C - 2) + 3 * w**2 - 2 * w**3,
        8 * C * (C + 1) + 12 * C * w - w**3,
    )


def identities():
    from sympy import discriminant, expand, factor, resultant, symbols

    C, r, L = symbols("C r L")
    K = C - 1
    b = 2 * C - 4
    A, B, N, M, R, S = equations(C, r)
    for f in (
        -(N**3) + B * (3 * N + b * B) ** 2 - C * K * A * R**2,
        C * A**3 - M**3 - K * B * S**2,
        N * B.diff(r) - N.diff(r) * B - 3 * K * C * R,
        M * A.diff(r) - M.diff(r) * A - 3 * K * (1 - r) * S,
    ):
        assert expand(f) == 0

    # E+: y² = E(x). The double-tangent test for a nonvertical flex.
    def E(x):
        return x**3 + (-3 * x + b) ** 2

    x = -4 * (1 + L + L**2)
    for f in (
        E(x) + 3 * (L * x) ** 2,
        E(r).diff(r).subs(r, x) ** 2 - 4 * E(x) * (3 * x + 9),
    ):
        assert expand(f.subs(C, 2 * L**3)) == 0
    # Roots of the first and twisted second elliptic cubics.
    U, T = symbols("U T")
    u = -U - 5 + 2 * b / U
    t = 1 - T + T**2
    for expr, poly, v in (
        (U**3 * A.subs(r, u), E(U), U),
        (U**3 * (N + U * B).subs(r, u), E(U), U),
        (B.subs(r, t), T**3 + C, T),
        ((M + T * A).subs(r, t), T**3 + C, T),
    ):
        assert (expand(expr).as_poly(v) % poly.as_poly(v)).is_zero

    guards = {
        "discriminant_E": discriminant(E(r), r),
        "discriminant_AB": discriminant(A * B, r),
        "resultant_N_B": resultant(N, B, r),
        "resultant_M_A": resultant(M, A, r),
    }
    for p in (19, 643):
        k = 32 * pow(15, -1, p) % p
        assert all(int(f.subs(C, k)) % p for f in guards.values())
    return {i: str(factor(f)) for i, f in guards.items()}


def model(p):
    C = 32 * pow(15, -1, p) % p
    K = C - 1
    b = (2 * C - 4) % p
    assert (C * K * (C - 2) * (C + 1)) % p
    return C, K, b


def traces(p):
    C, K, b = model(p)

    def elliptic(f):
        values = [f(r) % p for r in range(p)]
        return -sum(chi(r, p) for r in values), 1 + values.count(0)

    a, e = elliptic(lambda x: x**3 + (-3 * x + b) ** 2)
    v, j = elliptic(lambda x: 1 + x**3)
    w, k = elliptic(lambda x: 1 + x**3 * pow(C, -1, p))
    f = [prod(equations(C, x)[:2]) % p for x in range(p)] + [1]
    sigma = chi(C * K, p)
    geo = -sum(chi(x, p) for x in f)
    jac = -sum(chi(C * K * x, p) for x in f)
    assert jac == a + w == sigma * geo
    assert f.count(0) == e + k - 2
    old = 1 + p * p + p * (2 + e * j) + a * v
    new = 1 + p * p + p * (2 + e * k) + a * w
    return {
        "p": p,
        "sign": sigma,
        "elliptic": [a, v, w],
        "two_torsion": [e, j, k],
        "geometric_monic": geo,
        "covered": jac,
        "Kummer": [old, new],
        "b": 2 * p + a * w,
    }


def add(p, b, first, second, minus=False):
    """Chord sum in the two elliptic charts, with distinct abscissae."""
    (x, y), (u, v) = first, second
    l = (v - y) * pow(u - x, -1, p) % p
    r = (l * l - x - u - (0 if minus else 9)) % p
    s = (l * (x - r) - y) % p
    assert (s * s - r**3 - (1 if minus else (b - 3 * r) ** 2)) % p == 0
    return r, s


def reduce_class(p, c, U, W):
    """Generic effective degree-two representative relative to the pole pair."""
    from sympy import Poly, symbols

    C, K, b = model(p)
    assert (c**3 - C) % p == 0
    (u, y), (X, eta) = U, W
    assert (y**2 - u**3 - (-3 * u + b) ** 2) % p == (eta**2 - 1 - X**3) % p == 0
    r = symbols("r")
    A, B, N, M, R, S = [Poly(a, r, modulus=p) for a in equations(C, r)]
    f = C * K * A * B
    assert f.is_sqf
    d = (N + u * B).monic()
    e = (M + c * X * A).monic()
    assert d.degree() == e.degree() == 3
    D = d * e
    assert D.is_sqf and D.gcd(f).degree() == 0
    first = y * B**2 * R.invert(d) % d
    second = C * eta * A**2 * S.invert(e) % e
    V = first + d * ((second - first) * d.invert(e) % e)
    assert V % d == first and V % e == second
    for k in (4, 2):
        D = (V * V - f).exquo(D).monic()
        V = V % D
        assert D.degree() == k and (V * V - f) % D == 0 * D

    def coeffs(a, n):
        return [int(a.nth(i)) % p for i in range(n)]

    l, j, _ = coeffs(D, 3)
    m, n = coeffs(V, 2)
    Z = (m * m - j * m * n + l * n * n) * pow(C * K, -1, p) % p
    assert V.degree() <= 1
    return {"D": [l, j, 1], "V": [m, n], "Z": Z}


def branches(p, zeta, c, tau):
    C, K, b = model(p)
    assert (zeta * zeta + zeta + 1) % p == (c**3 - C) % p == (5 * tau**3 - 3) % p == 0
    pair = []
    for i in range(3):
        h = zeta**i * tau % p
        u = (-3 - 11 * h * pow(3, -1, p) - 13 * pow(5 * h, -1, p)) % p
        v = (-(zeta**i)) % p
        assert (u**3 + (-3 * u + b) ** 2) % p == (v**3 + 1) % p == 0
        pair.append(
            ((-u - 5 + 2 * b * pow(u, -1, p)) % p, (1 - c * v + c * c * v * v) % p)
        )
    roots = [a for a, _ in pair] + [b0 for _, b0 in pair]
    assert len(set(roots)) == 6 and 0 not in roots
    assert all(equations(C, a)[0] % p == equations(C, w)[1] % p == 0 for a, w in pair)
    d = pow(2 * K * K, -1, p)
    assert d * d * prod(roots) % p == 1
    t = {T: d * prod(roots[i] for i in sg.PSI[T]) % p for T in sg.TRIPLES}
    for size in range(3):
        for face in combinations(sg.V, size):
            assert prod(y for T, y in t.items() if set(face) <= set(T)) % p == 1
    g = [t[tuple(map(int, f))] for f in ("024", "025", "034", "035", "023")]
    x = [
        (sum(u for T, u in t.items() if i in T) - sum(t.values()) * pow(2, -1, p)) % p
        for i in sg.V
    ]
    assert sum(x) % p == sum(k**3 for k in x) % p == 0
    y = [(k * k - sg.dot(x, x) * pow(6, -1, p)) % p for k in x]
    assert sg.quartic(y) % p == 0
    return {"roots": roots, "d": d, "g": g, "x": x, "polar": y}


def coordinates(p, columns, target):
    # Cramer's rule. The first four coordinates form an affine chart
    # on the span of the four tangent vectors in both certificates.
    m = len(columns)

    def det(cols):
        return sg.det([v[:m] for v in cols]) % p

    inv = pow(det(columns), -1, p)
    return [det(columns[:i] + [target] + columns[i + 1 :]) * inv % p for i in range(m)]


def combine(p, columns, v):
    return [sg.dot(q, v) % p for q in zip(*columns, strict=True)]


def quartic_lift(p, labels, rep):
    x, y, r = labels["x"], labels["polar"], labels["roots"]
    nodes = {
        pair: [a % p for a in sg.node(m, x)]
        for pair, m in zip(sg.OUT, sg.M, strict=True)
    }
    quadratics = {(i, j): [r[i] * r[j] % p, (-r[i] - r[j]) % p, 1] for i, j in sg.EDGES}
    frame = [(0, 1), (0, 2), (1, 2)]
    orient = (3, 4)
    V = [nodes[h] for h in frame]
    U = [quadratics[h] for h in frame]
    e = coordinates(p, V + [y], nodes[orient])[:3]
    b = coordinates(p, U, quadratics[orient])
    assert all(b) and all(e)

    def lift(q):
        return combine(
            p,
            V,
            [
                e[i] * v * pow(b[i], -1, p) % p
                for i, v in enumerate(coordinates(p, U, q))
            ],
        )

    def ABC(z):
        return (
            sg.quadratic(y, z) % p,
            (
                4 * sg.dot(y, z) * sg.dot(z, z)
                - 16 * sum(i * j**3 for i, j in zip(y, z, strict=True))
            )
            % p,
            sg.quartic(z) % p,
        )

    for h, v in nodes.items():
        w = lift(quadratics[h])
        c = coordinates(p, V + [y], w)
        d = coordinates(p, V + [y], v)
        assert any(c[:3]) and any(d[:3])
        assert all(
            (c[i] * d[j] - c[j] * d[i]) % p == 0 for i, j in combinations(range(3), 2)
        )
        assert ABC(v)[0] and ABC(v)[1:] == (0, 0)
        assert not sum(v) % p and not sg.dot(v, x) % p
        assert combine(p, V + [y], c) == w and combine(p, V + [y], d) == v

    rho = ABC(lift([0, 0, 1]))[1] * pow(prod(r), -1, p) % p
    assert rho
    for a in range(7):
        a2, b3, _ = ABC(lift([a * a, -2 * a, 1]))
        assert not a2 and (rho * prod(z - a for z in r) - b3) % p == 0
    q, Z = rep["D"], rep["Z"]
    w = lift(q)
    A, B, C = ABC(w)
    assert (Z * Z - prod(sg.dot(q, [1, h, h * h]) for h in r)) % p == 0
    assert (B * B - 4 * A * C - (rho * Z) ** 2) % p == 0
    s = (rho * Z - B) * pow(2 * A, -1, p) % p
    out = combine(p, [w, y], [1, s])
    assert sg.quartic(out) % p == sum(out) % p == sg.dot(x, out) % p == 0
    return {"rho": rho, "coefficients": [A, B, C], "s": s, "point": out}


def witness(p):
    C, _, b = model(p)
    if p == 19:
        zeta, c, tau = 7, 5, 10
        U, W = (4, 10), (2, 16)
    else:
        assert p == 643
        zeta, c, tau, L, s = 177, 11, 351, 53, 185
        U, W = (3, 630), (2, 640)
    lab = branches(p, zeta, c, tau)
    rep = reduce_class(p, c, U, W)
    lift = quartic_lift(p, lab, rep)
    P, Q = (0, b), (0, 1)
    examples = {}

    def test(name, A, B, equal):
        X = add(p, b, U, A) if A else U
        Y = add(p, b, W, B, True) if B else W
        dst = reduce_class(p, c, X, Y)
        assert (dst == rep) == equal
        examples[name] = [X, Y, dst]

    test("PQ", P, Q, True)
    test("first_only", P, None, False)
    if p == 643:
        assert (2 * L**3 - C) % p == (s**3 - 4) % p == (c * s - 2 * L) % p == 0
        delta = (2 * zeta + 1) % p
        x = -4 * (1 + L + L**2) % p
        R = (x, delta * L * x % p)
        S = (-s % p, delta)
        assert (
            (R[1] ** 2 - x**3 - (-3 * x + b) ** 2) % p
            == (S[1] ** 2 - S[0] ** 3 - 1) % p
            == 0
        )
        test("RS", R, S, True)
        test("both_inverted", (x, -R[1]), (S[0], -S[1]), True)
        test("wrong_sign", R, (S[0], -S[1]), False)
    return {
        "p": p,
        "labels": lab,
        "initial": [U, W],
        "reduced": rep,
        "quartic": lift,
        "translations": examples,
    }


def run():
    return {
        "polynomial_certificates": identities(),
        "point_counts": [
            traces(p) for p in (7, 13, 19, 29, 31, 37, 43, 61, 73, 79, 97, 101, 643)
        ],
        "marked_maps": [witness(p) for p in (19, 643)],
    }
