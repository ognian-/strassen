"""Trace exceptions, fixed unit lines and signed laps for the comparison bank."""

from decimal import Decimal as D
from decimal import localcontext
from math import isqrt

from ..fiftysix import interfaces as I
from .jointbank import labelled


def exceptions():
    # For tr W=0, tr(TW)=v, det W=1.
    def count(m, v):
        return sum(
            (p * p - 5 * p * r + r * r + v * r + 1) % m == 0
            for p in range(m)
            for r in range(m)
        )

    assert count(3, 0) == count(4, 1) == count(4, -1) == 0
    early = []
    for f, t in [(5, 23), (24, 110)]:
        for H in range((-2 if f == 5 else -6), (1 if f == 5 else -3)):
            D0 = (t - H) ** 2 - 20 * (f * f - H * H - 1)
            assert 21 * D0 - (21 * H - t) ** 2 == 500
            valid = [
                (s * isqrt(D0) - t + H) // 10
                for s in (-1, 1)
                if isqrt(D0) ** 2 == D0 and (s * isqrt(D0) - t + H) % 10 == 0
            ]
            early.append([f, H, D0, valid])
    roots = [21 * b * b - 500 for b in (14, 25, 26, 27)]
    assert all(isqrt(x) ** 2 != x for x in roots)
    return early, roots


def row(v, M):
    a, b, c, d = M
    x, y = v
    return (a * x + c * y, b * x + d * y)


def norm(u):
    return sum(s * s for s in u).sqrt()


def residual(v, M, sign):
    u = row(v, M)
    return norm([x - sign * y for x, y in zip(u, v, strict=True)]) / norm(v)


def measure(k, side, lam):
    M = I.product(I.header(k)[side])
    R = I.multiply(M, M)
    weight = norm(list(map(D, M)))
    top = ((weight**2 + (weight**4 - 4).sqrt()) / 2).sqrt()
    axis = (D(0), D(1))
    stable = (D(1), -lam)
    first = residual(axis, M, 1)
    one = residual(stable, M, 1)
    minus = residual(stable, M, -1)
    two = residual(stable, R, 1)
    assert (
        (minus < D("1.17") and two < D("1.10"))
        if not side
        else (minus > D("1.26") and two > D("1.29"))
    )
    if k >= 3:
        for d in [weight, top]:
            assert first / d > D(".199") if not side else first / d < D(".173")
    return [
        int(first**2 + D("0.5")),
        *(f"{v:.12f}" for v in (first / weight, first / top, one, minus, two)),
    ]


def triple(k):
    z = []
    for i, base in enumerate(((19, -81, 4, -17), (23, -121, 4, -21))):
        w = labelled(k, i)
        C = I.product(w)
        assert I.multiply(I.product(I.header(k)[i]), C) == base
        lows = []
        for j in range(1, k + 3):
            for d, code in enumerate(I.header(j)):
                a, _b, _c, e = I.multiply(I.product(code), C)
                if abs(a + e) <= 2:
                    lows.append([j, d, a + e])
        gold = [[k - 2, i, -2], [k - 1, i, 0], [k, i, 2]]
        if i and k == 3:
            gold.insert(0, [1, 0, 2])
        assert lows == gold
        z.append([len(w), lows])
    return [k, z]


def run(times, inputs):
    with localcontext() as ctx:
        ctx.prec = 145
        lam = (5 + D(21).sqrt()) / 2
        data = [
            [k, measure(k, 0, lam), measure(k, 1, lam)] for k in (*range(1, 11), 19, 40)
        ]
    return {
        "exception": exceptions(),
        "products": [triple(k) for k in range(3, 35)],
        "lines": data,
    }
