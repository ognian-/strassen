"""Dyadic disks. Only evaluations at real points use MPFR, directed both ways."""

from math import isqrt

import gmpy2 as g

BITS = 152
U = 1 << BITS
DOWN = g.context(precision=240, round=g.RoundDown)
UP = g.context(precision=240, round=g.RoundUp)


def ceil(x, d=U):
    return -(-x // d)


def band(lo, hi):
    assert lo <= hi
    x = (lo + hi) // 2
    return Disk(x, 0, hi - x)


class Disk:
    __slots__ = ("mag", "r", "x", "y")

    def __init__(self, x, y=0, r=0):
        self.x = x
        self.y = y
        self.r = r
        self.mag = isqrt(x * x + y * y) + 1
        assert r >= 0

    def __add__(self, z):
        return Disk(self.x + z.x, self.y + z.y, self.r + z.r)

    def __sub__(self, z):
        return Disk(self.x - z.x, self.y - z.y, self.r + z.r)

    def __mul__(self, z):
        return Disk(
            (self.x * z.x - self.y * z.y) // U,
            (self.x * z.y + self.y * z.x) // U,
            2 + ceil(self.mag * z.r + z.mag * self.r + self.r * z.r),
        )

    def half(self):
        return Disk(self.x // 2, self.y // 2, ceil(self.r, 2) + 1)

    def imaginary(self):
        return Disk(-self.y, self.x, self.r)

    def bounds(self):
        assert self.y == 0
        return self.x - self.r, self.x + self.r


def pi_constants():
    with DOWN:
        a = int(g.floor(g.const_pi() * U))
    with UP:
        b = int(g.ceil(g.const_pi() * U))
    assert b == a + 1
    return band(a, b), band(2 * U * U // b, ceil(2 * U * U, a))


PI, C = pi_constants()
TWO = Disk(2 * U)
ONE = Disk(U)
HALF = Disk(U // 2)
QTR = Disk(U // 4)


def trig(x, y):
    # Disk with real input encloses the argument of the real circular function.
    # Derivative bounded by one on the real axis. Hyperbolic endpoints are monotone.
    t = Disk(x) * PI
    lo, hi = (Disk(abs(y)) * PI).bounds()
    lo = max(0, lo)
    assert max(abs(t.x), hi) < 2**230
    with DOWN:
        s = int(g.floor(g.sin(g.mpfr(t.x) / U) * U)) - t.r
        c = int(g.floor(g.cos(g.mpfr(t.x) / U) * U)) - t.r
        h = int(g.floor(g.sinh(g.mpfr(lo) / U) * U))
        j = int(g.floor(g.cosh(g.mpfr(lo) / U) * U))
    with UP:
        v = band(s, int(g.ceil(g.sin(g.mpfr(t.x) / U) * U)) + t.r)
        w = band(c, int(g.ceil(g.cos(g.mpfr(t.x) / U) * U)) + t.r)
        H = band(h, int(g.ceil(g.sinh(g.mpfr(hi) / U) * U)))
        J = band(j, int(g.ceil(g.cosh(g.mpfr(hi) / U) * U)))
    if not y:
        return v, w
    I = H.imaginary()
    if y < 0:
        I = Disk(0) - I
    return v * J + w * I, w * J - v * I


def first(x, y, name):
    """Enclosures at the center, with all constants rounded outward."""
    z = Disk(x, y)
    s, c = trig(x, y)
    a = z.half() + QTR
    f = z + QTR - a * c
    d = ONE - c.half() + a * PI * s
    if name == "F":
        return f, d
    if name == "Fc":
        return f + C * s, d + TWO * c
    assert name in ("G0", "G2")
    b = (ONE if name == "G2" else Disk(-U)) - PI.half()
    h = b * (z - HALF) - QTR
    return f + s * s * h, d + TWO * PI * s * c * h + b * s * s


def iterate(z, name):
    """Taylor disk through order one, using a separate second derivative bound."""
    f, d = first(z.x, z.y, name)
    a = z.mag + z.r
    with UP:
        e = int(g.ceil(g.exp(g.const_pi() * (abs(z.y) + z.r) / U) * U))
    # pi<4, pi^2<10, |b|<3. For Fc, F'' changes just the sign of the sine.
    scale = 7 * U + 5 * a
    if name.startswith("G"):
        scale += ceil((60 * a + 60 * U) * e)
    second = ceil(scale * e)
    r = f.r + ceil((d.mag + d.r) * z.r) + ceil(second * z.r * z.r, 2 * U * U)
    return Disk(f.x, f.y, r)
