"""Isolate the six real transition widths and check continuous attainment."""

from fractions import Fraction as Q
from itertools import product

from ._arcs import locate
from ._bounds import D, I, band

CASES = (
    (16, 15, 7289),
    (18, 15, 7801),
    (19, 15, 8040),
    (16, 32, 3313),
    (18, 32, 3694),
    (19, 32, 3887),
)
PREC = 30


def point(a, b):
    s = 2 + a + b
    return ((2 * a + 1) / (2 * s)).sqrt(), ((2 * b + 1) / (2 * s)).sqrt()


def through(P, R):
    x = R[1] - P[1]
    y = P[0] - R[0]
    h = x * P[0] + y * P[1]
    assert x.l > 0 and y.l > 0 and h.l > 0
    z = (x * x + y * y - h * h).sqrt()
    return (y - z) / (x + h), (y + z) / (x + h)


def other(A, t):
    x, y = A
    return (x - 1 + t * y) / ((1 + x) * t - y)


def margin(a, b, p):
    x, y = p
    return 1 + a * b - (1 - a * b) * x - (a + b) * y


def ellipse(a, b, u, v):
    x, y, h = 1 - a * b, a + b, 1 + a * b
    W = x**2 / u + y**2 / v
    return h * h - W, (x / u) ** 2 / W


def candidate(m, n, w):
    m = I.from_number(m)
    P = point(m, n + w)
    R = point(m + n + w, n)
    if n == 15:
        Z = point(m + n + 2 * w, 0)
        a, c = through(Z, P)
        t = other(R, a)
        u = 1 + 2 / (2 * (m + w) + 1)
        f = ellipse(t, c, u, 1)[0]
        S = (1 - t * c) / u / (1 + t * c), (t + c) / (1 + t * c)
        y = ((2 * (m + w) + 1) * (S[1] / S[0]) ** 2 - 1) / 2
    else:
        Z = point(m + w, 0)
        S = point(m + w, n)
        a, t = through(Z, R)
        c = other(S, t)
        f = -margin(a, c, P)
        y = I.from_number(n)
    return f, (a, t, c), (Z, R, S, P), y


def isolate(m, n, d, digits=PREC):
    a = d * 10 ** (digits - 3)
    b = a + 10 ** (digits - 3)

    def sign(k):
        x = candidate(m, n, I.from_number(Q(k, 10**digits)))[0]
        assert x.l > 0 or x.h < 0
        return x

    assert sign(a).l > 0 and sign(b).h < 0
    while b - a > 1:
        z = (a + b) // 2
        if sign(z).l > 0:
            a = z
        else:
            b = z
    box = band(Q(a, 10**digits), Q(b, 10**digits))
    assert box.l * 1000 > d * D
    assert sign(a).l > 0 and sign(b).h < 0
    return box, [sign(v).report(42) for v in (a, b)]


def contact_check(m, n, w, T, S, y, strict=False):
    # m,n are integers. Work with the entire parameter interval for w.
    p = I.from_number(m)
    q = I.from_number(n)
    corners = {}
    arcs = []
    for d in (0, 1):
        for i, j in product((0, 1), repeat=2):
            x = p + i * w
            b = q + j * w
            corners[d, 0, i, j] = point(x + d * b, 0)
            corners[d, 1, i, j] = point(x + d * b, b)
        arcs.append(
            (
                corners[d, 0, 0, 0],
                corners[d, 0, 1, 1],
                I.from_number(1),
                I.from_number(3),
            )
        )
        for j in (0, 1):
            v = 1 + 2 / (2 * (q + j * w) + 1)
            arcs.append((corners[d, 1, 0, j], corners[d, 1, 1, j], I.from_number(1), v))
        for i in (0, 1):
            g = p + i * w + Q(1 - d, 2)
            arcs.append(
                (corners[d, 1, i, 0], corners[d, 1, i, 1], 1 + 1 / g, 1 - d / g)
            )
    if n == 15:
        touch = [{(1, 1, 1, 0)}, set(), {(1, 0, 1, 1), (0, 1, 0, 1)}]
        assert y.inside(n, n + w)
        assert all(
            (u - v).l <= 0 <= (u - v).h for u, v in zip(S, point(p + w, y), strict=True)
        )
    else:
        touch = [
            {(1, 1, 1, 0), (0, 0, 1, 0), (0, 0, 1, 1)},
            {(0, 1, 1, 0)},
            {(0, 1, 0, 1)},
        ]
    lower = []
    active = []
    tangents = []
    for i, (a, b) in enumerate(zip(T, T[1:] + T[:1], strict=True)):
        scores = []
        for j, P in corners.items():
            f = margin(a, b, P) if i < 2 else -margin(a, b, P)
            if not strict and j in touch[i]:
                assert f.l <= 0 <= f.h
            else:
                assert f.l > 0, (i, j, f)
                scores.append(f)
        lower.append(min(v.report(42 if strict else 24)[0] for v in scores))
        if i == 2:
            continue
        for j, (A, B, u, v) in enumerate(arcs):
            z, x = ellipse(a, b, u, v)
            l, r = sorted([A[0] ** 2, B[0] ** 2], key=lambda t: t.l)
            if x.h < l.l or x.l > r.h:
                continue
            assert x.inside(l, r)
            if not strict and n == 15 and (i, j) == (1, 4):
                assert z.l <= 0 <= z.h
                active.append([i, j])
            else:
                assert z.l > 0, (i, j, z)
            tangents.append([i, j, z.report(42 if strict else 24), x.report()])
    assert active == ([[1, 4]] if not strict and n == 15 else [])
    return lower, tangents


def project(p):
    x, y = p
    return y / (1 + x), (1 - x) / (1 + x)


def exclusion(T, contacts, outer, shape):
    Z, R, S, P = map(project, contacts)
    z = [(Q(u, outer["n"]), Q(v, outer["n"])) for u, v in outer["bounds"]]
    for v, (l, h) in zip(T, z, strict=True):
        assert v.inside(l, h)
    (_a, b), (first, last), (d, _e) = z
    assert all(x.inside(b, d) for x, _ in (Z, R, S, P))
    assert R[0].inside(b, first) and S[0].inside(last, d)
    conditions = [
        (R if shape == 15 else Z, P, first),
        (R, Z if shape == 15 else P, last),
    ]
    result = []
    for (l, f), (p, v), bound in conditions:
        r, h = S
        assert l.inside(b, first)

        # Clear (t-l)(r-t) in the necessary lower-chord inequality.
        def val(tx, l=l, f=f, r=r, h=h, p=p, v=v):
            L = l * tx - f
            U = h - r * tx
            return L * U - p * (L * (r - tx) + U * (tx - l)) + v * (tx - l) * (r - tx)

        k = -l * r + p * (l + r) - v
        assert k.h < 0 and val(bound).l > 0, (k, val(bound))
        v0 = val(T[1])
        assert v0.l <= 0 <= v0.h
        result.append([k.report(), val(bound).report()])
    return result


def rationality(m, n, T, X):
    if n == 15:
        # If both Z and R are rational the two pairs of squares
        # differ by 3. Away from the denominators check modulo 5.
        squares = {i * i % 5 for i in range(5)}
        g = 2 * m + 1
        options = [
            (d, e)
            for d in range(5)
            for e in (0, 1)
            if d + e
            and all(
                k % 5 in squares
                for k in (
                    d + 30 * e,
                    d - 3 * e,
                    2 * d - (g + 33) * e,
                    2 * d - (g + 36) * e,
                )
            )
        ]
        assert not options
        return {"modulus": 5, "possible": options}
    a, t, _ = T
    x, h, L = 1 - a * t, a + t, 1 + a * t
    second = []
    for B, (_, Y) in zip((0, n), X[:2], strict=True):
        v = 1 + Q(2, 2 * B + 1)
        r = 2 * L * h / v / (x * x + h * h / v) - Y
        second.append(Q(2 * B + 1, 2) / r**2 - 2 - 2 * B)
    assert second[0].h < second[1].l
    # 65/(2m+1) is not a rational square.
    from math import isqrt

    k = 65 * (2 * m + 1)
    assert isqrt(k) ** 2 < k
    return {"conjugate": [v.report() for v in second], "product": k}


def verify(m, n, d):
    w, ends = isolate(m, n, d)
    f, T, X, y = candidate(m, n, w)
    assert f.l <= 0 <= f.h
    a, t, c = T
    assert a.l > 0 and t.inside(a, c) and (1 - c).l > 0
    margins, tangents = contact_check(m, n, w, T, X[2], y)
    outer = locate(m, n, d)
    signs = exclusion(T, X, outer, n)
    x, v = X[-1]
    rate = (-(1 - a * c) * x + (a + c) * v * (2 * m + 3) / (2 * (n + w) + 1)) / (
        2 * (m + n + w + 2)
    )
    assert rate.h < 0
    # Rational arc parameters, valid at the lower end of the bracket.
    # Verify a strictly positive margin including all possible extrema.
    small = I(w.l, w.l)
    B, _ = isolate(m, n, d, 50)
    assert w.l < B.l <= B.h < w.h
    R = [Q((u.l + u.h) // 2, D) for u in candidate(m, n, B)[1]]
    params = [I.from_number(r) for r in R]
    proof = contact_check(m, n, small, params, X[2], y, True)
    witness = [list(map(str, R)), proof]
    return {
        "m": m,
        "n": n,
        "w": w.report(PREC),
        "endpoints": ends,
        "triangle": [u.report() for u in T],
        "contacts": [[x.report(), y.report()] for x, y in X],
        "parameter": y.report(),
        "derivative": rate.report(),
        "margins": margins,
        "arcs": tangents,
        "outer": outer,
        "obstruction": signs,
        "rational": rationality(m, n, T, X),
        "inner": witness,
    }


def run(times, inputs):
    return [verify(*p) for p in CASES]
