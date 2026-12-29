"""Check both support metrics on long alternations of equal and unequal widths."""

from decimal import Decimal as D
from decimal import localcontext

from ..fiftysix import twolimits as tw
from .reflection import arms, obs, stretch


def top(z, word):
    n = len(word)
    a = tw.base(z)[0]
    f = tw.normalized(z, 1, word)
    return ((f + (f * f - 4 * a ** (-2 * n)).sqrt()) / 2).ln() + n * a.ln()


def root(z, word):
    t = z.ln()

    def F(t):
        return 7 * t + top(t.exp(), word) / len(word)

    h = D("1e-43")
    for _ in range(7):
        y = F(t)
        if abs(y) < D("1e-102"):
            return t
        t -= 2 * h * y / (F(t + h) - F(t - h))
    raise AssertionError("precision")


def fmt(x):
    return f"{x:.14f}"


def asym(z, p, q):
    a, K, d = tw.base(z)
    fee = 2 * D("1.5").ln() if z == 1 else (7 + d) * D(2).ln()
    shift = (4 * p * d * K.ln() / (7 + d)).exp()
    return 4 * a**2 * (1 - K**-2) ** 2 * q * shift / fee


def price(z, u, v, w):
    if z == 1:
        gap = (top(z, u) - top(z, v)) / (2 * len(u) * D("1.5").ln())
    else:
        gap = (root(z, v) - root(z, u)) / D(2).ln()
    return w * tw.base(z)[0] ** w * gap


def inspect(z, b, tail, d):
    x, y = arms(b, tail)
    A, B = obs(x), obs(y)
    p = D(A[0]) / len(x)
    q = D(A[4] - B[4]) / len(x)
    limit = asym(z, p, q)
    a = tw.base(z)[0]
    data = []
    for m in (1, 2, 3, 10, 15, 26):
        u, v = ("".join(str(3 + t) for t in stretch(x0, m, d)) for x0 in (x, y))
        w = 4 * m + 2 * d + 2
        value = price(z, u, v, w)
        assert value * (-1) ** (d + 1) > 0
        data.append([m, w, fmt(value), fmt(abs(value) / limit)])
    assert abs(abs(value) / limit - 1) < D("0.025")
    return [b, tail, d, fmt(limit), fmt(limit / a), data]


def run(times, inputs):
    out = {}
    with localcontext() as ctx:
        ctx.prec = 125
        for key, z in (("plane", D(1)), ("address", tw.alternating())):
            best = asym(z, D("0.5"), D("0.25"))
            a = tw.base(z)[0]
            out[key] = {
                "limits": [fmt(best), fmt(best / a)],
                "prior": fmt(best / 3),
                "checks": [inspect(z, *t) for t in ((4, 2, 0), (6, 0, 0), (6, 0, 1))],
            }
    return out
