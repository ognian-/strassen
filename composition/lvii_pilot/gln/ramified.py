"""Small exact quotient rings for the filtered Frobenius checks.

Assume p prime. The coefficient of X^i is stored modulo the indicated
power of p. All pivot steps operate in O/(pi^precision), pi^e=p.
"""

from fractions import Fraction


class Truncation:
    def __init__(self, p, e, precision):
        assert min(e, precision) > 0 and p >= 2
        self.p, self.e, self.precision = p, e, precision
        self.mods = tuple(p ** max(0, (precision + e - 1 - i) // e) for i in range(e))
        self.zero = (0,) * e

    def term(self, val, unit=1):
        """unit may be any p-integral rational, even zero."""
        assert val >= 0
        if not unit or val >= self.precision:
            return self.zero
        u = Fraction(unit)
        q, i = divmod(val, self.e)
        mod = self.mods[i]
        t = [0] * self.e
        t[i] = u.numerator * pow(u.denominator, -1, mod) * self.p**q % mod
        return tuple(t)

    def sub(self, x, y):
        return tuple((a - b) % m for a, b, m in zip(x, y, self.mods, strict=True))

    def mul(self, x, y):
        if x == self.zero or y == self.zero:
            return self.zero
        t = [0] * self.e
        for i, a in enumerate(x):
            if a:
                for j, b in enumerate(y):
                    if b:
                        k = i + j
                        if k < self.e:
                            t[k] += a * b
                        else:
                            t[k - self.e] += a * b * self.p
        return tuple(v % m for v, m in zip(t, self.mods, strict=True))

    def order(self, x):
        best = self.precision
        for i, z in enumerate(x):
            if i >= best:
                break
            if z:
                while z % self.p == 0:
                    i += self.e
                    z //= self.p
                best = min(best, i)
        return best

    def down(self, x, power):
        """One choice of lift of x/pi^power, accurate through precision-power."""
        y = []
        for i in range(self.e):
            q, j = divmod(i + power, self.e)
            coeff, rem = divmod(x[j], self.p**q)
            assert rem == 0
            y.append(coeff)
        return tuple(y)

    def smith(self, rows):
        """Return elementary exponents, capped at precision, one per row."""
        a = list(map(list, rows))
        assert not a or len(set(map(len, a))) == 1
        out = []
        while a:
            d, i, j = min(
                (
                    (self.order(v), r, s)
                    for r, row in enumerate(a)
                    for s, v in enumerate(row)
                    if v != self.zero
                ),
                default=(self.precision, 0, 0),
            )
            if d == self.precision:
                out.extend([d] * len(a))
                break
            out.append(d)
            top = a.pop(i)
            unit = self.down(top.pop(j), d)
            assert self.order(unit) == 0
            for r, row in enumerate(a):
                entry = row.pop(j)
                if entry != self.zero:
                    other = self.down(entry, d)
                    # Multiply by a unit and subtract a multiple of the
                    # pivot row. All factors multiplied by a partial quotient
                    # are divisible by pi^d. No precision is lost.
                    a[r] = [
                        self.sub(self.mul(unit, x), self.mul(other, y))
                        for x, y in zip(row, top, strict=True)
                    ]
        assert out == sorted(out)
        return out
