"""Projective form of the triangle and first derivatives on closed boxes."""

from fractions import Fraction as Q
from functools import cache
from math import sqrt as scalar_root

from ..fiftythree._bounds import I, band

num = I.from_number


class Dual:
    """Interval extension in rectangle origin n and width w."""

    __slots__ = ("a", "n", "w")

    def __init__(self, a, n=0, w=0):
        self.a, self.n, self.w = map(num, (a, n, w))

    def __neg__(self):
        return Dual(-self.a, -self.n, -self.w)

    def __add__(self, z):
        if not isinstance(z, Dual):
            return Dual(self.a + z, self.n, self.w)
        return Dual(self.a + z.a, self.n + z.n, self.w + z.w)

    __radd__ = __add__

    def __sub__(self, z):
        return self + (-z)

    def __rsub__(self, z):
        return -self + z

    def __mul__(self, z):
        if not isinstance(z, Dual):
            return Dual(self.a * z, self.n * z, self.w * z)
        return Dual(
            self.a * z.a, self.n * z.a + self.a * z.n, self.w * z.a + self.a * z.w
        )

    __rmul__ = __mul__

    def __truediv__(self, z):
        if not isinstance(z, Dual):
            return self * (1 / num(z))
        q = self.a / z.a
        return Dual(q, (self.n - q * z.n) / z.a, (self.w - q * z.w) / z.a)

    def __rtruediv__(self, z):
        return Dual(z) / self

    def __pow__(self, p):
        assert p == 2
        return Dual(self.a**2, 2 * self.a * self.n, 2 * self.a * self.w)

    def sqrt(self):
        y = self.a.sqrt()
        return Dual(y, self.n / (2 * y), self.w / (2 * y))


def root(u):
    if hasattr(u, "sqrt"):
        return u.sqrt()
    if isinstance(u, float):
        return scalar_root(u)
    from gmpy2 import sqrt

    return sqrt(u)


def project(a, b):
    # alpha, beta-alpha^2. The variance has a stable expression.
    s = a + b + 2
    x = root((2 * a + 1) / (2 * s))
    y = root((2 * b + 1) / (2 * s))
    return y / (1 + x), 1 / (s * (1 + x) ** 2)


def alpha(U):
    return U[0]


def beta(U):
    p, g = U
    return p**2 + g


def through(L, R):
    h = (beta(R) - beta(L)) / (alpha(R) - alpha(L))
    d = alpha(L) * h - beta(L)
    c = (h + root(h**2 - 4 * d)) / 2
    return d / c, c


def other(x, U):
    p, g = U
    return p + g / (p - x)


def test(a, b, U):
    p, g = U
    return (a - p) * (b - p) + g


def alt(m, kind):
    return "J" if kind == "J" or (m == 16 and kind == "E") else "H"


def active(m, n, w, kind):
    q = m + w
    Z = project(n + q + w, 0)
    P = project(n * 0 + m, n + w)
    R = project(n + q, n)
    H = project(q, 0)
    J = project(n + m, 0)
    L = J if alt(m, kind) == "J" else H
    xA, cA = through(Z, P)
    xB, tB = through(L, R)
    a = xA if kind in "IE" else xB
    c = cA if kind in "IE" else other(a, P)
    t = tB if kind in "JH" else other(a, R)
    u = 1 + 2 / (2 * q + 1)
    tangent = ((2 * q + 1) * (u * (t + c) / (1 - t * c)) ** 2 - 1) / 2
    S = project(q, tangent if kind == "I" else n)
    equation = (
        2 * (1 - t * c) ** 2 / (2 * q + 3) - (t - c) ** 2
        if kind == "I"
        else test(t, c, S)
    )

    # F_S(tB,cB)-F_S(tA,cA)=(xB-xA)*delta. Keep the
    # divided difference before evaluating the interval.
    def rate(U):
        f, g = U
        return g / ((f - xA) * (f - xB))

    delta = rate(R) * (cA - alpha(S)) + rate(P) * (tB - alpha(S))
    opposite = test(xB, tB, H if kind == "J" else J)
    return {
        "q": q,
        "A": (xA, other(xA, R), cA),
        "B": (xB, tB, other(xB, P)),
        "T": (a, t, c),
        "U": (Z, P, R, S, H, J, L),
        "root": equation,
        "endpoint": tangent - n,
        "delta": delta,
        "opposite": opposite,
    }


def along(V, key):
    t = V["root"]
    assert t.w.h < 0
    return V[key].n - V[key].w * t.n / t.w


@cache
def guess(m, n, kind):
    lo, hi = 0.1, 12.0
    for _ in range(48):
        w = (lo + hi) / 2
        if active(m, float(n), w, kind)["root"] > 0:
            lo = w
        else:
            hi = w
    return Q(round((lo + hi) * 5e9), 10**10)


@cache
def width(m, n, kind, precision=9):
    # Double precision only proposes a starting interval.
    z = guess(m, n, kind)
    d = 10**precision
    left, right = int((z - Q(1, 10**8)) * d), int((z + Q(1, 10**8)) * d)

    def sign(i):
        y = active(m, num(n), num(Q(i, d)), kind)["root"]
        assert y.l * y.h > 0
        return 1 if y.l > 0 else -1

    assert sign(left) == 1 and sign(right) == -1, (m, n, kind, z)
    if precision > 9:
        while right - left > 1:
            i = (left + right) // 2
            if sign(i) > 0:
                left = i
            else:
                right = i
    return Q(left, d), Q(right, d)


def evaluate(m, n, kind, precision=9):
    return active(m, num(n), band(*width(m, n, kind, precision)), kind)


EVENTS = {
    16: [
        ("I", "E", "endpoint", 25),
        ("E", "J", "delta", 26),
        ("J", "H", "opposite", 29),
    ],
    18: [("I", "E", "endpoint", 26), ("E", "H", "delta", 27)],
    19: [("I", "E", "endpoint", 27), ("E", "H", "delta", 27)],
}


@cache
def switch(m, left, right, key, n0):
    from ..fiftythree._bounds import D

    # Interval Newton's point iteration supplies a proposed address only.
    n = num(n0)
    w = num(guess(m, Q(n0), left))
    for _ in range(8):
        X = active(m, Dual(n, 1), Dual(w, 0, 1), left)
        p, q = X["root"], X[key]
        det = p.n * q.w - p.w * q.n
        a = n - (q.w * p.a - p.w * q.a) / det
        b = w - (p.n * q.a - q.n * p.a) / det
        n = num(Q(a.l + a.h, 2 * D))
        w = num(Q(b.l + b.h, 2 * D))
    # Certification uses signs on both sides, plus monotonicity on
    # the whole interval checked for both parameterizations.
    den = 10**40
    u = Q(n.l * den // D, den)
    v = u + Q(1, den)
    legs = []
    spans = []
    for kind in (left, right):
        ends = []
        for point in (u, v):
            lo, hi = width(m, point, kind, 55)
            spans.extend((lo, hi))
            price = active(m, num(point), band(lo, hi), kind)[key]
            ends.append(price)
        sign = -1 if key == "opposite" and kind == "H" else 1
        assert (sign * ends[0]).l > 0 and (sign * ends[1]).h < 0
        legs.append([z.report(55) for z in ends])
    table = {}
    common = band(min(spans), max(spans))
    for kind in (left, right):
        V = active(m, Dual(band(u, v), 1), Dual(common, 0, 1), kind)
        e = V["root"]
        assert e.n.h < 0 and e.w.h < 0
        assert e.a.l <= 0 <= e.a.h and V[key].a.l <= 0 <= V[key].a.h
        slope = -e.n / e.w
        drift = along(V, key)
        assert drift.l * drift.h > 0
        table[kind] = {
            "parameters": [x.a.report(30) for x in V["T"]],
            "derivative": slope.report(24),
            "contactRate": drift.report(24),
            "angles": [x.a.report(30) for x in V["A"] + V["B"]],
        }
    assert common.report(30)[1] - common.report(30)[0] == 1
    return (u, v), {
        "event": key,
        "transition": [left, right],
        "n": band(u, v).report(40),
        "w": common.report(30),
        "signs": legs,
        "legs": table,
    }


def stages(m):
    lo = Q(15)
    for row in EVENTS[m]:
        (a, b), _ = switch(m, *row)
        yield row[0], lo, b
        lo = a
    yield "H", lo, Q(32)
