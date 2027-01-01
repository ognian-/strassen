"""Small exact cyclotomic field with integer polynomial reduction."""

from fractions import Fraction
from functools import cache
from math import gcd


# Phi_33=(X^22+X^11+1)/(X^2+X+1)
def modpoly():
    terms = [int(i % 11 == 0) for i in range(23)]
    f = [0] * 21
    for j in range(20, -1, -1):
        f[j] = terms[j + 2]
        for i in range(j, j + 3):
            terms[i] -= f[j]
    assert not any(terms)
    return f


MOD = modpoly()
LOW = [(i, x) for i, x in enumerate(MOD[:-1]) if x]


class K:
    """Represent a rational linear combination of powers of xi_33."""

    __slots__ = ("d", "n")

    def __init__(self, n, d=1):
        a = list(n) if isinstance(n, (list, tuple)) else [n]
        while len(a) > 20:
            c = a.pop()
            if c:
                for i, x in LOW:
                    a[len(a) - 20 + i] -= c * x
        while a and not a[-1]:
            a.pop()
        assert d
        h = gcd(d, *a) * (1 if d > 0 else -1)
        self.n = tuple(x // h for x in a)
        self.d = d // h

    def __neg__(self):
        return K(self.n, -self.d)

    def __add__(self, u):
        if not isinstance(u, K):
            u = K(u)
        if not self:
            return u
        if not u:
            return self
        a = [x * u.d for x in self.n] + [0] * max(0, len(u.n) - len(self.n))
        for i, x in enumerate(u.n):
            a[i] += x * self.d
        return K(a, self.d * u.d)

    __radd__ = __add__

    def __sub__(self, u):
        return self + (-u)

    def __rsub__(self, u):
        return u + (-self)

    def __mul__(self, u):
        if not self or not u:
            return ZERO
        if not isinstance(u, K):
            return K([v * u for v in self.n], self.d)
        a = [0] * (len(self.n) + len(u.n) - 1)
        for i, x in enumerate(self.n):
            if x:
                for j, y in enumerate(u.n):
                    a[i + j] += x * y
        return K(a, self.d * u.d)

    __rmul__ = __mul__

    def __pow__(self, r):
        if r < 0:
            return inv(self) ** (-r)
        if not r:
            return ONE
        if r == 1:
            return self
        a = self ** (r // 2)
        return a * a * self if r % 2 else a * a

    def __truediv__(self, u):
        return self * inv(u) if isinstance(u, K) else K(self.n, self.d * u)

    def __rtruediv__(self, u):
        return u * inv(self)

    def __bool__(self):
        return bool(self.n)

    def __eq__(self, u):
        if not isinstance(u, K):
            u = K(u)
        return self.n == u.n and self.d == u.d

    def __hash__(self):
        return (
            hash((self.n, self.d))
            if len(self.n) > 1
            else hash(Fraction(self.n[0] if self.n else 0, self.d))
        )

    def __repr__(self):
        return f"{list(self.n)}/{self.d}"

    def packet(self):
        return [self.n, self.d]


ZERO = K(0)
ONE = K(1)
X = K([0, 1])
T = X**3
ETA = -(X**22)
assert X**33 == T**11 == ETA**6 == 1 and ETA**3 == -1


@cache
def inv(a):
    assert a
    # Multiply all nonidentity Galois conjugates.
    if len(a.n) == 1:
        return K(a.d, a.n[0])
    x = ONE
    for i in range(2, 33):
        if gcd(i, 33) == 1:
            x *= galois(a, i)
    d = x * a
    assert len(d.n) == 1
    return x * d.d / d.n[0]


@cache
def galois(a, i):
    return sum((c * X ** ((j * i) % 33) for j, c in enumerate(a.n) if c), ZERO) / a.d
