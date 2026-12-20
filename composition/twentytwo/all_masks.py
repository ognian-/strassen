"""An exact compact Jones family. Formal indeterminate U is a Pell coordinate."""

from fractions import Fraction
from functools import cache

from .saturation import power
from .variations import j as schedules
from .variations import letters, pell


class Poly:
    def __init__(self, coef):
        self.v = tuple(coef)

    @staticmethod
    def wrap(x):
        return x if isinstance(x, Poly) else Poly((x,))

    def __add__(self, other):
        a, b = self.v, self.wrap(other).v
        v = list(a) + [0] * max(0, len(b) - len(a))
        for i, t in enumerate(b):
            v[i] += t
        return Poly(v)

    __radd__ = __add__

    def __mul__(self, other):
        a, b = self.v, self.wrap(other).v
        v = [0] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                if x and y:
                    v[i + j] += x * y
        return Poly(v)

    __rmul__ = __mul__

    def __sub__(self, other):
        return self + (-1) * other

    def __rsub__(self, other):
        return (-1) * self + other

    def __pow__(self, p):
        assert p == 2
        return self * self

    def __bool__(self):
        # The leading term dominates at U >= a^8 > 2^1440.
        nz = [x for x in self.v if x]
        if not nz:
            return False
        assert abs(nz[-1]) * 2**1440 > sum(map(abs, nz[:-1]))
        return True


class PellQuotient:
    def __init__(self, u):
        self.u = u

    def __pow__(self, p):
        assert p == 2
        return self.u


@cache
def params(e, fail6, fail7, fail11):
    a, o = pell(e, 1)
    assert a > 2**180 and o * o == 1 + e**3 * (e + 2) * (a + 1) ** 2
    mod = 16 * a * a
    z, y = power(a, 16 * a, mod)
    assert y == 0 and (z - 1) % (4 * a) == 0
    u = Poly([0, 1])
    E = a + u * u * (u * u - a)
    x = 2 * a * a - 1 + u * ((8 * a - 17) * fail6)
    numerator = 2 * E * E - 1 - x
    assert numerator.v[0] == 0
    c = Poly(numerator.v[1:]) + fail11
    assert c.v[-1] > 0 and c.v[-1] * a**3 > sum(abs(v) for v in c.v[:-1])
    d = (E - 1) * Fraction(1, 4 * a)
    r = 0 if fail7 else PellQuotient((u * u - 1) * Fraction(1, (a * a - 1) * mod * mod))
    return a, o, u, c, d, r, x


def residuals(f):
    def b(k):
        return (f >> (k - 1)) & 1

    e = 32 + b(4)
    a, o, u, c, d, r, x = params(e, b(6), b(7), b(11))
    row = dict(
        a=a,
        b=b(9) + b(12),
        c=c,
        d=d,
        e=e,
        f=17 + b(3),
        g=b(2),
        h=2,
        i=b(10),
        j=5,
        l=1,
        m=a + b(9) * (6 * a - 10),
        n=2,
        o=o + b(5),
        p=3,
        q=16,
        r=r,
        s=1 + u * b(6) + b(13),
        t=3 * b(9) + b(14),
        u=u,
        v=2 * a - 3 + b(8),
        w=1 + b(1),
        x=x,
        y=2 * a,
        z=9,
    )
    return schedules.p.constraints(tuple(row.get(k, 0) for k in letters))


def run(times, inputs):
    seen = set()
    for f in range(1 << 14):
        v = residuals(f)
        check = sum(1 << i for i, x in enumerate(v) if x)
        assert f == check
        seen.add(check)
    return dict(
        total=len(seen), zero=0 in seen, anchor_bits=[pell(e, 1)[0].bit_length() for e in [32, 33]]
    )
