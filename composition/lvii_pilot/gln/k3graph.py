"""Two elliptic pencils give a reversible graph from Km(Aminus) to Ytw.

Independent polynomial identities, and exact forward, inverse and
differential checks on the two-dimensional input with a fixed base parameter.
"""

from itertools import product

from sympy import Poly, cancel, discriminant, expand, rem, symbols


def symbolic():
    p, q, r, s, u, v, w, A = symbols("p q r s u v w A")
    # Hesse coordinates and the invariant norm.
    D = -4 / (27 * A + 4)
    t = p + q
    den = D * (3 * t + 2)
    S = 8 / den
    vsq = -3 * (12 * (p - q) / den) ** 2
    E = vsq - S**3 - 9 * S**2 + 24 * S / D - 16 / D**2
    assert cancel(E.subs(A, (p**3 + q**3) / 2 - p * q)) == 0
    assert (
        cancel(
            (-3 * (r - s) ** 2 / (r + s) ** 2 - 1 + 1 / (r + s) ** 3) * (r + s) ** 3
            - (1 - 4 * (r**3 + s**3))
        )
        == 0
    )
    pair = v**3 - 3 * u * v * w**2 + 2 * (A + u) * w**3
    assert (
        expand(
            pair.subs(
                {
                    v: p * p * r + q * q * s,
                    w: p * s + q * r,
                    A: (p**3 + q**3) / 2 - p * q,
                    u: p * q,
                }
            )
            - (p**3 - q**3) ** 2 * (r**3 + s**3)
        )
        == 0
    )

    # Both quadratic discriminants. I,J normalization checked below.
    R, b, z, t, h, U, Y = symbols("R b z t h U Y")
    Q = first(b, w, A)
    lam = b - w
    a1 = lam * R + w**3 - A
    a2 = R - a1 - w**2
    F = pair - (A + u) ** 2 + u**3
    assert expand(F.subs({u: a1, v: a2}) - R * (Q[0] * R**2 + Q[1] * R + Q[2])) == 0
    q1 = quartic1(b, A)
    assert expand(Q[1] ** 2 - 4 * Q[0] * Q[2] - poly(q1, w)) == 0
    c = -27 * A - 2
    z1 = 3 * b - 1
    f = b**3 - b**2 - A
    assert expand(cubic(z1, c) - 27 * f) == 0
    g9 = (3 * z1**2 - 3) ** 2 - (8 * z1 + 4 * c / 3) * cubic(z1, c)
    I, J = ij(q1)
    assert expand(I) == expand(J + 48 * f**2 * g9) == 0
    assert (
        cancel(
            h**2 * cubic(z, c)
            + 2 * h * (3 * z**2 - 3)
            + 8 * z
            + 4 * c / 3
            - h**2 * cubic(z + 2 / h, c)
            + 4 * (z + 2 / h)
            - 4 * c / 3
        )
        == 0
    )
    a2, b2, c2 = second(t, U, r)
    q2 = quartic2(U, r)
    assert expand(b2 * b2 - 4 * a2 * c2 - poly(q2, t)) == 0
    assert (
        expand(
            (r + t * s) ** 3
            - 3 * (r + s)
            + 3 * r
            - r**3
            - U**2 * cubic(r + s, 3 * r - r**3)
            - s * (a2 * s**2 + b2 * s + c2)
        )
        == 0
    )
    I, J = ij(q2)
    assert (
        expand(I)
        == expand(
            -J
            + 27
            * 432
            * U**2
            * (U**2 - 1) ** 2
            * ((((3 * r - r**3) ** 2 - 4) * U**2) + 4)
        )
        == 0
    )

    # General conversion of a quartic pointed at infinity to a short model.
    l, k, i, j, n = symbols("l k i j n")
    C = (l * l, k, i, j, n)
    X, Y = short(t, w, C, l)
    I, J = ij(C)

    def zero(expr):
        v = cancel(expr).as_numer_denom()[0]
        return rem(Poly(v, w), Poly(w * w - poly(C, t), w)).is_zero

    assert zero(Y**2 - X**3 + I * X / 3 + J / 27)
    assert zero(w * X.diff(t) + poly(C, t).diff(t) * X.diff(w) / 2 - Y)
    xx, ww = unshort(X, Y, C, l)
    assert cancel(xx - t) == cancel(ww - w) == 0
    return {
        "discriminant": str(discriminant(cubic(z, A), z)),
        "quartics": 2,
        "all_remainders": 0,
    }


def cubic(x, c):
    return x**3 - 3 * x + c


def first(b, phi, A):
    l = b - phi
    h = phi**3 - A
    return (
        3 * l * l - 3 * l + 1,
        3 * (2 * l - 1) * h + 3 * (l - 1) * phi**2 - l * l,
        3 * (h * h + h * phi**2 + phi**4),
    )


def quartic1(b, A):
    return (
        (3 * b - 2) ** 2,
        -4 * (6 * A + 3 * b**3 - 6 * b**2 + 4 * b),
        -6 * (-9 * A * b + 2 * A + b**3 - 2 * b**2),
        -4 * b * (9 * A * b - 3 * A + b**2),
        -3 * A**2 + 12 * A * b**3 - 6 * A * b**2 + b**4,
    )


def second(t, U, r):
    return t**3 - U**2, 3 * r * (t**2 - U**2), 3 * (r**2 * t - U**2 * r**2 + U**2 - 1)


def quartic2(U, r):
    # Square of the linear coefficient minus four times the exterior product.
    B = U**2
    C = B - 1 - B * r * r
    return (
        -3 * r * r,
        -12 * C,
        -18 * r * r * B,
        12 * B * r * r,
        9 * r * r * B * B + 12 * B * C,
    )


def poly(q, t):
    v = q[0]
    for x in q[1:]:
        v = v * t + x
    return v


def ij(q):
    a, b, c, d, e = q
    return (
        12 * a * e - 3 * b * d + c * c,
        72 * a * c * e + 9 * b * c * d - 27 * a * d * d - 27 * b * b * e - 2 * c** 3,
    )


def short(t, w, q, l):
    a, b, c, d, _ = q
    h = 2 * l * w + 2 * a * t * t + b * t
    X = h + c / 3
    return X, ((4 * a * h + 4 * a * c - b * b) * t + b * h + 2 * a * d) / (2 * l)


def unshort(X, Y, q, l):
    a, b, c, d, _ = q
    h = X - c / 3
    t = (2 * l * Y - b * h - 2 * a * d) / (4 * a * h + 4 * a * c - b * b)
    return t, (h - 2 * a * t * t - b * t) / (2 * l)


class Jet:
    """Value in a prime field with two independent first derivatives."""

    __slots__ = ("n", "v", "x", "y")

    def __init__(self, n, v, x=0, y=0):
        self.n = n
        self.v = v % n
        self.x = x % n
        self.y = y % n

    def __eq__(self, m):
        if isinstance(m, int):
            return self.v == m % self.n and self.x == self.y == 0
        return (self.n, self.v, self.x, self.y) == (m.n, m.v, m.x, m.y)

    def __neg__(self):
        return Jet(self.n, -self.v, -self.x, -self.y)

    def __add__(self, m):
        if isinstance(m, int):
            return Jet(self.n, self.v + m, self.x, self.y)
        return Jet(self.n, self.v + m.v, self.x + m.x, self.y + m.y)

    __radd__ = __add__

    def __sub__(self, m):
        return self + -m

    def __rsub__(self, m):
        return m + -self

    def __mul__(self, m):
        if isinstance(m, int):
            return Jet(self.n, self.v * m, self.x * m, self.y * m)
        return Jet(
            self.n,
            self.v * m.v,
            self.x * m.v + self.v * m.x,
            self.y * m.v + self.v * m.y,
        )

    __rmul__ = __mul__

    def inv(self):
        if self.v == 0:
            raise ZeroDivisionError
        a = pow(self.v, -1, self.n)
        return Jet(self.n, a, -a * a * self.x, -a * a * self.y)

    def __truediv__(self, m):
        return self * (Jet(self.n, m).inv() if isinstance(m, int) else m.inv())

    def __rtruediv__(self, m):
        return m * self.inv()

    def __pow__(self, power):
        if power < 0:
            return self.inv() ** (-power)
        if power == 0:
            return Jet(self.n, 1)
        return Jet(
            self.n,
            pow(self.v, power, self.n),
            power * self.x * pow(self.v, power - 1, self.n),
            power * self.y * pow(self.v, power - 1, self.n),
        )


def ell(a, delta, point):
    p, q, r, s = point
    d = (a * a - 1) * (3 * (p + q) + 2)
    return 8 / d, -12 * delta * (p - q) / d, 1 / (r + s), -delta * (r - s) / (r + s)


def invariants(p, q, r, s):
    return p * q, p * s + q * r, p * p * r + q * q * s


def constants(a):
    D = a * a - 1
    c = 2 * (a * a + 1) / D
    return D, c, -(c + 2) / 27


def forward(a, delta, root, coords):
    D, c, A = constants(a)
    u, phi, v = coords
    assert delta * delta == -3 and cubic(root, c) == 0
    assert v**3 + u**3 + phi**6 - 3 * u * v * phi**2 == (A + u - phi**3) ** 2
    R = u + v + phi**2
    b = (A + u - phi**3) / R + phi
    f = b**3 - b * b - A
    k, j, _ = first(b, phi, A)
    w = 2 * k * R + j
    q = quartic1(b, A)
    assert w * w == poly(q, phi)
    x, y = short(phi, w, q, 3 * b - 2)
    z = 3 * b - 1
    Y, W = -x / (4 * f), 3 * y / (4 * f)
    h = (W - 3 * z * z + 3) / cubic(z, c)
    Z = z + 2 / h
    U = delta * h / 2
    assert U**2 * cubic(Z, c) == Y**3 - 3 * Z + c
    t = (Y - root) / (Z - root)
    k, j, _ = second(t, U, root)
    w = 2 * k * (Z - root) + j
    q = quartic2(U, root)
    assert w * w == poly(q, t)
    x, y = short(t, w, q, delta * root)
    L = 4 * (U * U - 1)
    X = x / (delta**2 * L)
    M = -y / (delta**3 * L)
    T = 2 * (M - c * U * U) / L
    assert U**2 * (T * T + c * T + 1) == X**3 + T**2
    t0 = D * T + 1 + a * a
    d = t0 * t0 - 4 * a * a
    out = t0, d * X, U * d * d / D
    assert out[2] ** 2 == out[1] ** 3 + d**3 * T**2
    return out


def inverse(a, delta, root, out):
    D, c, A = constants(a)
    T0, x, y = out
    T = (T0 - 1 - a * a) / D
    d = T0**2 - 4 * a * a
    U = D * y / d**2
    L = 4 * (U**2 - 1)
    X = x / d
    M = L * T / 2 + c * U**2
    t, w = unshort(
        delta**2 * L * X, -(delta**3) * L * M, quartic2(U, root), delta * root
    )
    k, j, _ = second(t, U, root)
    m = (w - j) / (2 * k)
    Z, Y = m + root, t * m + root
    h = 2 * U / delta
    z = Z - 2 / h
    W = h * cubic(z, c) + 3 * z * z - 3
    b = (z + 1) / 3
    f = b**3 - b * b - A
    phi, w = unshort(-4 * f * Y, 4 * f * W / 3, quartic1(b, A), 3 * b - 2)
    k, j, _ = first(b, phi, A)
    R = (w - j) / (2 * k)
    u = (b - phi) * R + phi**3 - A
    v = R - u - phi**2
    return u, phi, v


def points(n, a):
    _, _, A = constants(a)
    P = []
    B = []
    for i, j in product(range(n), repeat=2):
        if (i**3 + j**3 - 2 * A.v - 2 * i * j) % n == 0:
            den = (3 * j * j - 2 * i) % n
            if den:
                P.append(
                    (Jet(n, i, 1), Jet(n, j, (2 * j - 3 * i * i) * pow(den, -1, n)))
                )
        if (4 * (i**3 + j**3) - 1) % n == 0 and j:
            B.append((Jet(n, i, 0, 1), Jet(n, j, 0, -i * i * pow(j * j, -1, n))))
    return P, B


def jac(x, y):
    return (x.x * y.y - x.y * y.x) % x.n


def roundtrips(n, param, cap=6):
    a = Jet(n, param)
    D, c, A = constants(a)
    delta = next(Jet(n, i) for i in range(n) if (i * i + 3) % n == 0)
    zeta = (delta - 1) / 2
    R = [Jet(n, i) for i in range(1, n) if cubic(Jet(n, i), c) == 0]
    if not R:
        return []
    P, B = points(n, a)
    reports = []
    for root, delta0 in product(R, [delta, -delta]):
        passed = skips = 0
        first_example = None
        for (p, q), (r, s) in product(P, B):
            assert p**3 + q**3 == 2 * A + 2 * p * q and r**3 + s**3 == Jet(n, 1) / 4
            try:
                S, V, X, H = ell(a, delta0, (p, q, r, s))
                assert V**2 == S**3 + 9 * S**2 - 24 * S / D + 16 / D**2
                assert H**2 == 1 - X**3
                if V.v * H.v == 0:
                    raise ZeroDivisionError
                C = invariants(p, q, r, s)
                assert (
                    C
                    == invariants(q, p, s, r)
                    == invariants(zeta * p, q / zeta, zeta * r, s / zeta)
                )
                out = forward(a, delta0, root, C)
                rec = inverse(a, delta0, root, out)
                assert rec == C
                t, x, y = out
                if not y.v:
                    raise ZeroDivisionError
                det = jac(t, x) * pow(y.v, -1, n) % n
                cot = jac(S, X) * pow(V.v * H.v, -1, n) % n
                assert cot and det == 3 * cot % n, (n, param, det, cot)
                if first_example is None:
                    first_example = {
                        "hesse": [t.v for t in (p, q, r, s)],
                        "Ytw": [t.v for t in out],
                        "factor": det * pow(cot, -1, n) % n,
                    }
                passed += 1
                if passed == cap:
                    break
            except ZeroDivisionError:
                skips += 1
        assert passed == cap, (n, param, passed)
        reports.append(
            {
                "prime": n,
                "parameter": a.v,
                "delta": delta0.v,
                "root": root.v,
                "first": first_example,
                "tested": passed,
                "outside_chart": skips,
            }
        )
    return reports


def run():
    data = []
    for n in (61, 73, 103, 109):
        # rank-jump parameter values and zero constant where available
        params = {2, 3, pow(3, -1, n)} | {
            i for i in range(1, n) if (i * i + 1) % n == 0
        }
        for v in sorted(params):
            data += roundtrips(n, v)
    assert all(
        any(v["prime"] == n and v["parameter"] == 2 for v in data)
        for n in (61, 73, 103)
    )
    return {
        "symbolic": symbolic(),
        "trials": sum(v["tested"] for v in data),
        "charts": data,
    }
