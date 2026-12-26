"""Integer outward rounding at a chosen binary scale."""

from gmpy2 import isqrt, mpz


def interval(precision):
    scale = mpz(1) << precision

    class Ball:
        __slots__ = ("hi", "lo")

        def __init__(self, l, h):
            assert l <= h
            self.lo, self.hi = l, h

        @classmethod
        def value(cls, n, d=1):
            assert d > 0 and isinstance(n, (mpz, int)) and isinstance(d, (mpz, int))
            return cls((scale * n) // d, -((-scale * n) // d))

        def __neg__(self):
            return Ball(-self.hi, -self.lo)

        def __add__(self, z):
            b = z if isinstance(z, Ball) else Ball.value(z)
            return Ball(self.lo + b.lo, self.hi + b.hi)

        __radd__ = __add__

        def __sub__(self, z):
            return self + (-z)

        def __rsub__(self, z):
            return -self + z

        def __mul__(self, z):
            b = z if isinstance(z, Ball) else Ball.value(z)
            p = (self.lo * b.lo, self.lo * b.hi, self.hi * b.lo, self.hi * b.hi)
            return Ball(min(p) >> precision, -((-max(p)) >> precision))

        __rmul__ = __mul__

        def inverse(self):
            assert self.lo * self.hi > 0
            return Ball(scale**2 // self.hi, -((-(scale**2)) // self.lo))

        def __truediv__(self, z):
            b = z if isinstance(z, Ball) else Ball.value(z)
            return self * b.inverse()

        def __rtruediv__(self, z):
            return z * self.inverse()

        def __pow__(self, p):
            assert p == 2
            return self * self

        def sqrt(self):
            assert self.lo > 0
            return Ball(isqrt(self.lo << precision), isqrt(self.hi << precision) + 1)

    return Ball.value
