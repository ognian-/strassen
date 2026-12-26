"""Two contact equations, a nonzero specialization and an integer height bound."""

from itertools import product

from ..fiftythree._bounds import D, I


def add(p, q, sign=1):
    assert len(p) == len(q)
    return [a + sign * b for a, b in zip(p, q, strict=True)]


def mul(p, q):
    h = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            h[i + j] += a * b
    return h


def coordinates(a, b):
    # Square both coordinates only after clearing the common denominator.
    h = 2 * (a + b + 2)
    return (
        h,
        I.from_number((2 * a + 1) * h).sqrt(),
        I.from_number((2 * b + 1) * h).sqrt(),
    )


def equations(kind, packet, w, m):
    (H, X, Y), *support = packet

    def coeff(u):
        a, b, c = u
        return [b - a, c], [-c, b + a]

    U, V = coeff((H, X, Y))
    (p, q), (r, s) = map(coeff, support[:2])
    if kind in "IE":
        f = add(mul(U, q), mul(V, p), -1)
    else:
        f = add(mul(U, s), mul(V, r), -1)
    A, B, C, D0 = mul(q, s), mul(p, r), mul(q, r), mul(p, s)
    if kind == "I":
        h, d = add(A, B, -1), add(C, D0, -1)
        g = [
            2 * a - (2 * (w + m) + 3) * b
            for a, b in zip(mul(h, h), mul(d, d), strict=True)
        ]
    else:
        (L, M, N) = support[2]
        g = [
            (L - M) * a + (L + M) * b - N * (c + d)
            for a, b, c, d in zip(A, B, C, D0, strict=True)
        ]
    return f, g


def check(f, g):
    # Leading coefficient and resultant are nonzero if the reduced
    # remainder is coprime to this quadratic. No numerical division.
    c, b, a = f
    while len(g) > 2:
        t = g[-1]
        g = [x * a for x in g[:-1]]
        g[-2] -= t * c
        g[-1] -= t * b
    v, u = g
    d = a * v * v - b * u * v + c * u * u
    assert a.l * a.h > 0 and d.l * d.h > 0
    return int(d.l > 0), min(abs(d.l), abs(d.h))


def height(m, n, kind):
    w = 1
    # The L1 bounds for the coordinate polynomials on the unit circle
    # are evaluated at 1 as all coefficients are nonnegative.
    left = {"E": m + n + 2 * w, "I": m + n + 2 * w, "J": m + n, "H": m + w}[kind]
    points = [(left, 0), (m, n + w), (m + n + w, n)]
    if kind != "I":
        points.append((m + w, n))
    C = [coordinates(a, b) for a, b in points]
    assert all(h * D + x.h + y.h < 512 * D for h, x, y in C)
    assert 2 + (2 * (m + 1) + 3) < 64
    flags = []
    for signs in product((-1, 1), repeat=2 * len(C)):
        data = [
            (h, signs[2 * i] * x, signs[2 * i + 1] * y) for i, (h, x, y) in enumerate(C)
        ]
        f, g = equations(kind, data, w, m)
        flags.append(check(f, g))
    # F has weight <2^19. G has weight <2^44 for a tangent and
    # <2^28 otherwise. Sylvester rows have these same bounds.
    power = (4 * 19 + 2 * 44 if kind == "I" else 2 * 19 + 2 * 28) * len(flags)
    return [power, len(flags), sum(x for x, y in flags), min(y for x, y in flags)]
