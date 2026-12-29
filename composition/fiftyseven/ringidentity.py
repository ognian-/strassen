"""Verify six equal-trace identities by bounded-degree integer interpolation."""

from ..fiftysix import compasspairs as c
from .doublepower import text
from .fifthprice import interlace
from .reflection import deck, obs, power


def trace(w, x, y):
    a, b, f, d = 1, 0, 0, 0
    for v in w:
        if v == 1:
            a, b, f, d = (
                -b + f * (y - x**2) - x * d,
                a + x * (b + f) + y * d,
                x * f + d,
                -f,
            )
        else:
            a, b, f, d = -f, -d, a + x * f, b + x * d
    return 2 * a + x * (b + f) + y * d


def expected(n, x, y):
    r = -(x**2) * (y - 2) * (x**2 - y - 2) ** 2
    return (
        r
        * {
            10: 0,
            12: 1,
            16: x**2 - y,
            18: 1,
            22: (y - 2) * (y - 1) * (x**4 + (y - 2) * x**2 + 1),
            32: (x**2 - y) * (x**2 * y - x**2 - y + 2),
        }[n]
    )


def check(u, v):
    n = len(u)
    assert power(u) == power(v)
    for x in range(n + 1):
        for y in range(n // 2 + 1):
            assert trace(u, x, y) - trace(v, x, y) == expected(n, x, y)
    k = next(j - 1 for j in range(1, n + 1) if deck(u, j) != deck(v, j))
    lag2 = power(c.alt(u))[1] - power(c.alt(v))[1]
    assert lag2 == 8 * (obs(u)[4] - obs(v)[4])
    return [
        n,
        k,
        sum(i == j for i, j in zip(u, u[1:] + u[:1], strict=True)),
        (n + 1) * (n // 2 + 1),
        expected(n, 3, 6),
        lag2,
    ]


def run(times, inputs):
    u, v = c.least(16)
    words = [
        tuple(tuple(int(i) - 3 for i in w) for w in (c.LOW, c.HIGH)),
        (u, v),
        interlace(u, v),
    ]
    for n, a, b in ((10, 55, 59), (18, 5839, 6767), (22, 104119, 153295)):
        words.append((text(a, n), text(b, n)))
    return sorted(check(x, y) for x, y in words)
