"""An interior physical-clock loss maximum, with outward integer bounds.

A pair represents a closed interval with common implicit denominator S.
The Decimal elementary calls use one full unit of this coarser scale
on each side. All other arithmetic uses integers.
"""

from decimal import Decimal, localcontext
from math import factorial

S = 10**48
T = 10**14


def val(i):
    return (i * S,) * 2


def ratio(i, j):
    return (i * S // j, -((-i * S) // j))


def plus(*rows):
    return tuple(map(sum, zip(*rows)))


def scale(r, n):
    return tuple(sorted([a * n for a in r]))


def div(r, n):
    return r[0] // n, -((-r[1]) // n)


def mul(p, q):
    data = [a * b for a in p for b in q]
    return (min(data) // S, -((-max(data)) // S))


def sample(row, fn):
    with localcontext() as ctx:
        ctx.prec = 96
        a, b = [int(getattr(Decimal(i) / S, fn)() * S) for i in row]
        assert max(abs(a), abs(b)) < 10000 * S
        return (a - 1, b + 1)


def constants():
    # Machin and alternating series. The next term is <1/S.
    def atan(k):
        assert k**121 > S
        return plus(
            *[ratio((-1) ** i, (2 * i + 1) * k ** (2 * i + 1)) for i in range(60)],
            (0, 1),
        )

    pi = plus(scale(atan(5), 16), scale(atan(239), -4))
    # Euler-Maclaurin through B8 with next-term bound.
    n = 4096
    gamma = plus(
        *[ratio(1, j) for j in range(1, n + 1)],
        scale(sample(val(n), "ln"), -1),
        ratio(-1, 2 * n),
        ratio(1, 12 * n**2),
        ratio(-1, 120 * n**4),
        ratio(1, 252 * n**6),
        ratio(-1, 240 * n**8),
        (0, ratio(1, 132 * n**10)[1]),
    )
    return pi, gamma, sample(val(2), "sqrt")


def jet(t, pi, gamma):
    a = sample(t, "sqrt")
    assert a[1] <= 12 * S and a[0] > 0
    log = plus(sample(a, "ln"), gamma)
    cs = val(1)
    sn = val(0)
    ci = log
    si = div(scale(pi, -1), 2)
    power = val(1)
    for k in range(1, 121):
        power = div(mul(power, a), k)
        term = scale(power, (-1) ** (k // 2))
        if k % 2:
            sn = plus(sn, term)
            si = plus(si, div(term, k))
        else:
            cs = plus(cs, term)
            ci = plus(ci, div(term, k))
    assert 12**121 * S < factorial(121)
    err = (-1, 1)
    cs, sn, ci, si = [plus(q, err) for q in (cs, sn, ci, si)]
    x = sample(plus(mul(cs, ci), mul(sn, si), scale(log, -1)), "exp")
    psi = plus(mul(sn, ci), scale(mul(cs, si), -1))
    return x, psi


def critical():
    pi, gamma, c = constants()

    def point(v):
        x, u = jet(ratio(3 * v, 4 * T), pi, gamma)
        y, w = jet(ratio(3 * v, 2 * T), pi, gamma)
        derivative = plus(scale(mul(c, mul(y, w)), 9), scale(mul(x, u), -7))
        assert derivative[0] * derivative[1] > 0
        return x, y, derivative

    low = 4 * T
    high = 64 * T
    while low + 1 < high:
        v = (low + high) // 2
        if point(v)[2][0] > 0:
            low = v
        else:
            high = v
    left, right = point(low), point(high)
    assert left[2][0] > 0 > right[2][1]
    x, y = [(right[j][0], left[j][1]) for j in (0, 1)]
    price = plus(val(27), scale(x, 7), scale(y, -9))
    assert 27 * S < price[0] < price[1] < 28 * S
    return dict(
        scale=S, time_scale=T, time=[low, high], jets=[left, right], price=price
    )
