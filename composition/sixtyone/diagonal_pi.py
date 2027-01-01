"""Positive depth laws, exact rational error enclosures and the angular inverse."""

from decimal import Decimal, localcontext
from fractions import Fraction as Q
from itertools import accumulate
from math import comb, lcm

from ._write import emit
from .diagonal import mass


def decimal(q):
    with localcontext() as ctx:
        ctx.prec = 12
        return str(Decimal(q.numerator) / Decimal(q.denominator))


def atan(r):
    n = 216
    t = sum(Q((-1) ** j, (2 * j + 1) * r ** (2 * j + 1)) for j in range(n))
    return t, t + Q(1, (2 * n + 1) * r ** (2 * n + 1))


def bounds():
    a, b = atan(5)
    c, d = atan(239)
    return 16 * a - 4 * d, 16 * b - 4 * c


def law(n, name):
    if name == "chebyshev":
        p = [1]
        for j in range(n):
            num = 2 * (n * n - j * j) * p[-1]
            den = (j + 1) * (2 * j + 1)
            assert num % den == 0
            p.append(num // den)
        return p
    if name == "direct":
        return [0] * n + [1]
    return [comb(n, j) * (2**j if name == "centred" else 1) for j in range(n + 1)]


def coeff(p):
    total = sum(p)
    return [(-1) ** i * (total - s) for i, s in enumerate(accumulate(p[:-1]))]


def table(n, name, interval):
    p = law(n, name)
    a = sum(p)
    c = coeff(p)
    g = Q(sum(map(abs, c)), a)
    assert g == Q(sum(j * t for j, t in enumerate(p)), a)
    den = [mass(2 * i + 1).denominator for i in range(n)]
    common = lcm(*den)
    terms = [v * (common // d) for v, d in zip(c, den, strict=True)]
    y = 3 + 2 * Q(sum(terms), a * common)
    lo, hi = interval
    assert y < lo or y > hi
    lower, upper = sorted([abs(y - lo), abs(y - hi)])
    assert upper - lower < lower / 10**24
    err = Q(max(p[0], abs(sum((-1) ** j * t for j, t in enumerate(p)))), a)
    assert upper <= err / 6
    row = {
        "gain": str(g),
        "relative_bound": decimal(err),
        "error": decimal(upper),
        "numerator": str(y.numerator),
        "denominator": str(y.denominator),
        "bits": {
            "common": common.bit_length(),
            "scale": a.bit_length(),
            "largest_term": max(x.bit_length() for x in terms),
            "accumulator": max(abs(x).bit_length() for x in accumulate(terms)),
            "numerator": y.numerator.bit_length(),
            "denominator": y.denominator.bit_length(),
        },
    }
    if name == "chebyshev":
        assert a * a - 8 * (sum(map(abs, c)) // (2 * n)) ** 2 == 1
        limit = err / (Q(1, 4) + n * n / (2 * g) - g)
        row.update(
            cutoff=str(limit),
            delta=decimal(limit),
            bits_needed=(limit.denominator - 1).bit_length()
            if limit.numerator == 1
            else ((limit.denominator - 1) // limit.numerator).bit_length(),
        )
    return row


def prefix(n):
    from sympy import Matrix

    ps = [law(k, "chebyshev") for k in range(n, 2 * n)]
    rows = [coeff(p)[:n] for p in ps]
    rank = Matrix(rows).rank()
    assert rank == n
    p = ps[0]
    q = law(n + 1, "chebyshev")
    A = sum(p)
    B = sum(q)
    rates = [
        Q(B * x - A * y, B * u)
        for x, y, u in zip(accumulate(p), accumulate(q[:-1]), p, strict=True)
    ]
    assert all(0 <= v <= 1 for v in rates)
    assert len(set(rates)) > 1
    return {"pre": n, "rank": rank, "advance": list(map(str, rates))}


def run():
    interval = bounds()
    return {
        "tables": {
            n: {
                name: table(n, name, interval)
                for name in ("direct", "euler", "centred", "chebyshev")
            }
            for n in (1, 2, 4, 8, 16, 32, 64, 128, 256)
        },
        "prefixes": [prefix(n) for n in range(1, 13)],
    }


if __name__ == "__main__":
    emit(run)
