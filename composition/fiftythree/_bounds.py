"""Closed real intervals with integer endpoints at a single decimal scale."""

from fractions import Fraction
from math import isqrt

D = 10**78


class I:
    __slots__ = ("h", "l")

    def __init__(self, l, h):
        assert isinstance(l, int) and isinstance(h, int) and l <= h
        self.l = l
        self.h = h

    @staticmethod
    def from_number(v):
        if isinstance(v, I):
            return v
        assert isinstance(v, (int, Fraction))
        a, b = v.numerator * D, v.denominator
        return I(a // b, -(-a // b))

    def __add__(self, q):
        q = I.from_number(q)
        return I(self.l + q.l, self.h + q.h)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.h, -self.l)

    def __sub__(self, q):
        return self + (-q)

    def __rsub__(self, q):
        return -self + q

    def __mul__(self, q):
        q = I.from_number(q)
        m = [a * b for a in (self.l, self.h) for b in (q.l, q.h)]
        return I(min(m) // D, -(-max(m) // D))

    __rmul__ = __mul__

    def inverse(self):
        assert self.l * self.h > 0
        return I(D**2 // self.h, -(-(D**2) // self.l))

    def __truediv__(self, q):
        return self * I.from_number(q).inverse()

    def __rtruediv__(self, q):
        return self.inverse() * q

    def __pow__(self, p):
        assert p == 2
        if self.l <= 0 <= self.h:
            return I(0, -(-(max(-self.l, self.h) ** 2) // D))
        return self * self

    def sqrt(self):
        lo = isqrt(self.l * D)
        hi = isqrt(self.h * D)
        return I(lo, hi + (hi * hi != self.h * D))

    def report(self, precision=24):
        U = D // (10**precision)
        assert U > 0 and D == U * 10**precision
        return [self.l // U, -(-self.h // U)]

    def absmax(self):
        return max(abs(self.l), abs(self.h))

    def inside(self, q, r):
        return self.l > I.from_number(q).h and self.h < I.from_number(r).l

    def __repr__(self):
        return str(self.report(15))


def band(a, b):
    return I(I.from_number(a).l, I.from_number(b).h)
