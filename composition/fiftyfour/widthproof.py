"""Rational root exclusion for all 54 algebraic widths."""

from base64 import b64decode, b64encode
from fractions import Fraction as Q

import gmpy2 as g

from ..fiftythree._bounds import I, band
from ..fortyseven.common import get
from ._dyadic import interval
from ._parametric import active
from ._widthpoly import height


def approximate(row, h):
    with g.context(precision=2 * h + 350):
        n = g.mpfr(row["n"])

        def residual(w):
            return active(row["m"], n, w, row["kind"])["root"]

        p, q = [g.mpfr(k) / 10**30 for k in row["w"]]
        a, b = residual(p), residual(q)
        for _ in range(32):
            if not b or abs(p - q) < g.mpfr(2) ** (-2 * h - 128):
                break
            p, q = q, q - b * (q - p) / (b - a)
            a, b = b, residual(q)
        return q.as_integer_ratio()


def neighbors(x, y, H):
    a, b, c, d = 0, 1, 1, 0
    while y:
        h, r = divmod(x, y)
        if b + h * d > H:
            step = (H - b) // d
            a, b = a + step * c, b + step * d
            break
        a, b, c, d = c, d, a + h * c, b + h * d
        x, y = y, r
    if a * d > b * c:
        a, b, c, d = c, d, a, b
    return a, b, c, d


def pack(n):
    return b64encode(n.to_bytes((n.bit_length() + 7) // 8, "big")).decode("ascii")


def validate(row, h, record):
    a, b, c, d = (g.mpz.from_bytes(b64decode(x), "big") for x in record)
    H = g.mpz(1) << h
    assert b > 0 and d > 0 and b * c - a * d == 1
    assert max(b, d) <= H < b + d
    l, r = row["w"]
    assert a * 10**30 > b * l and c * 10**30 < d * r
    I = interval(2 * h + 256)
    n = I(row["n"])
    z = [active(row["m"], n, I(i, j), row["kind"])["root"] for i, j in [(a, b), (c, d)]]
    assert z[0].lo > 0 and z[1].hi < 0
    return [int(z[0].lo.bit_length()), int(z[1].hi.bit_length())]


def conjugates(row):
    # If both chords are rational and Q is irrational, these two
    # numbers must be the same Galois conjugate of Q.
    m, n, k = (row[i] for i in ("m", "n", "kind"))
    if k == "I":
        return []
    w = band(*(Q(u, 10**30) for u in row["w"]))
    q = m + w
    x, t, c = active(m, I.from_number(n), w, k)["T"]

    def mate(a, b, j):
        d, e, L = 1 - a * b, a + b, 1 + a * b
        v = 1 + Q(2, 2 * n + 1)
        Y = ((2 * n + 1) / (2 * (2 + n + q + j))).sqrt()
        other = 2 * L * e / (d * d * v + e * e) - Y
        assert other.l > 0
        return (2 * n + 1) / (2 * other**2) - 2 - n - j

    A, B = mate(x, t, n), mate(t, c, 0)
    assert (A - 4800).l > 0 and (40 - B).l > 0
    return [A.report(), B.report()]


def prove(row):
    m, n, k = (row[i] for i in ("m", "n", "kind"))
    H = height(m, n, k)
    h = H[0]
    points = neighbors(*approximate(row, h), g.mpz(1) << h)
    bounds = [pack(v) for v in points]
    return [m, n, k, H, bounds, validate(row, h, bounds), conjugates(row)]


def run(times, inputs):
    return [prove(row) for row in get("widthguards", inputs)]
