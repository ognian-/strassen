"""First and second derivatives on real parameter boxes."""

from ._bounds import I


class Jet:
    def __init__(self, a, b, c):
        self.a = a
        self.b = b
        self.c = c

    @staticmethod
    def var(x, k, n):
        return Jet(
            I.from_number(x),
            tuple(I.from_number(int(i == k)) for i in range(n)),
            tuple((I.from_number(0),) * n for _ in range(n)),
        )

    def coerce(self, other):
        return other if isinstance(other, Jet) else Jet.var(other, -1, len(self.b))

    def __add__(self, other):
        y = self.coerce(other)
        r = range(len(self.b))
        return Jet(
            self.a + y.a,
            tuple(self.b[i] + y.b[i] for i in r),
            tuple(tuple(self.c[i][j] + y.c[i][j] for j in r) for i in r),
        )

    __radd__ = __add__

    def __mul__(self, other):
        y = self.coerce(other)
        r = range(len(self.b))
        return Jet(
            self.a * y.a,
            tuple(self.b[i] * y.a + self.a * y.b[i] for i in r),
            tuple(
                tuple(
                    self.c[i][j] * y.a
                    + self.a * y.c[i][j]
                    + self.b[i] * y.b[j]
                    + self.b[j] * y.b[i]
                    for j in r
                )
                for i in r
            ),
        )

    __rmul__ = __mul__

    def __neg__(self):
        return self * (-1)

    def __sub__(self, y):
        return self + (-y)

    def __rsub__(self, y):
        return -self + y

    def chain(self, A, B, C):
        r = range(len(self.b))
        return Jet(
            A,
            tuple(B * x for x in self.b),
            tuple(
                tuple(B * self.c[i][j] + C * self.b[i] * self.b[j] for j in r)
                for i in r
            ),
        )

    def inverse(self):
        y = self.a.inverse()
        return self.chain(y, -y * y, 2 * y * y * y)

    def sqrt(self):
        y = self.a.sqrt()
        return self.chain(y, 1 / (2 * y), -1 / (4 * y**2 * y))

    def __truediv__(self, y):
        return self * self.coerce(y).inverse()

    def __rtruediv__(self, q):
        return self.inverse() * q
