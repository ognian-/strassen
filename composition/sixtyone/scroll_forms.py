"""Sparse polynomials over the marked cyclotomic basis for exact chart checks."""

from .scroll_field import ONE, ZERO


class P:
    def __init__(self, data):
        self.data = {a: x for a, x in data.items() if x}

    def __bool__(self):
        return bool(self.data)

    def __eq__(self, x):
        return self.data == x.data

    def __neg__(self):
        return self * (-1)

    def __add__(self, x):
        if isinstance(x, int) and x == 0:
            return self
        t = self.data.copy()
        for a, b in x.data.items():
            t[a] = t.get(a, ZERO) + b
        return P(t)

    __radd__ = __add__

    def __sub__(self, x):
        return self + (-x)

    def __mul__(self, x):
        if not isinstance(x, P):
            return P({a: b * x for a, b in self.data.items()})
        out = {}
        for i, v in self.data.items():
            for j, u in x.data.items():
                k = tuple(a + b for a, b in zip(i, j, strict=True))
                out[k] = out.get(k, ZERO) + v * u
        return P(out)

    def __pow__(self, n):
        assert n >= 1
        z = self
        for _ in range(1, n):
            z = z * self
        return z

    def partial(self, k):
        out = {}
        for t, c in self.data.items():
            if t[k]:
                v = list(t)
                v[k] -= 1
                out[tuple(v)] = c * t[k]
        return P(out)

    def packet(self):
        return [[a, x] for a, x in sorted(self.data.items())]


def generators(n):
    return [P({tuple(int(i == j) for j in range(n)): ONE}) for i in range(n)]


def det3(a, b, c):
    return sum(
        a[i] * (b[(i + 1) % 3] * c[(i - 1) % 3] - b[(i - 1) % 3] * c[(i + 1) % 3])
        for i in range(3)
    )


def determinant(A):
    if not A:
        return ONE
    return sum(
        (v * (-1) ** i) * determinant([r[:i] + r[i + 1 :] for r in A[1:]])
        for i, v in enumerate(A[0])
        if v
    )
