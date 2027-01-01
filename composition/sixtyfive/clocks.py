"""Exact late-clock witnesses from the finite continuants."""

from fractions import Fraction as Q

from ..sixtythree.rootlaw import ratio
from ._write import emit


def val(x, p):
    def v(n):
        r = 0
        while n % p == 0:
            n //= p
            r += 1
        return r

    x = Q(x)
    assert x
    return v(x.numerator) - v(x.denominator)


def determinant(r):
    return r[0] * r[2] - r[1] ** 2


def recover(r, p, stride=None):
    if not determinant(r):
        return [0, -val(r[1] / r[0], p), None]
    product = -val(determinant(r[1:]) / determinant(r), p)
    assert product % 2 == 0
    product //= 2
    u = [p ** (i * product) * x for i, x in enumerate(r)]
    if not stride:
        assert p >= 5
        a = val((u[2] - 2 * u[1] + u[0]) / (u[1] - u[0]), p)
        stride = product // a
    else:
        a = product // stride
    y = (1 + p**a) ** (2 * stride)
    diff = u[2] - 2 * y * u[1] + y * y * u[0]
    depth = val(diff**2 / determinant(u), p)
    assert depth % (2 * a) == 0
    return [depth // (2 * a), a, stride]


def check(h, p, a):
    m = p**a
    F = ratio(h, Q(1, m), h + 26)
    x = [m ** (k + 1) * v for k, v in enumerate(F)]
    assert all(v.denominator == 1 for v in x)
    if not h:
        assert all(v == 1 for v in x)
        return 0
    c = 3 if h == 1 else 4
    for k, n in enumerate(x):
        assert (n - k - 1 - m * ((2 * h + 1) * k + c * k * (k - 1) // 2)) % (m * m) == 0
    count = 0
    assert all(determinant(x[i : i + 3]) < 0 for i in range(len(x) - 2))
    for k in (h - 1, h, h + 4, h + 10):
        y = (1 + m) ** 2
        for b in range(1, 4):
            for d in range(b + 1, 5):
                w = [x[k + i] / (y**i) for i in (0, b, d)]
                L = b * (w[2] - w[0]) - d * (w[1] - w[0])
                t = L + m**h * (b * d * (d - b) // 2)
                assert not t or val(t, p) >= a * (h + 1)
        for stride in (1, 2, 3, 4, 5):
            if stride % p:
                data = [v * Q(-7, 13) for v in F[k : k + 4 * stride : stride]]
                assert recover(data, p, stride) == [h, a, stride]
                if p >= 5:
                    assert recover(data, p) == [h, a, stride]
                count += 1
    return count


def run():
    return {
        f"{p}^{a}": sum(check(h, p, a) for h in range(13))
        for p, a in [(2, 1), (2, 3), (3, 2), (5, 1), (7, 2), (11, 3)]
    }


if __name__ == "__main__":
    emit(run)
