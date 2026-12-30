"""Integral Newton interpolation for cyclic powers of one twist.

All matrix entries in the tests are integers. The compact calculation needs
arithmetic in degree at most j(j+1)/2+1 for block j, regardless of the period.
"""

from collections import Counter
from functools import cache
from math import gcd

from sympy import ZZ, Matrix, cyclotomic_poly
from sympy.matrices.normalforms import smith_normal_form


def trim(a):
    while a and a[-1] == 0:
        a.pop()
    return tuple(a)


def multiply(a, b):
    if not a or not b:
        return ()
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return trim(out)


def divide(a, f):
    """Quotient and remainder in ascending-power order, f monic."""
    assert f[-1] == 1
    v = list(a)
    out = [0] * (len(v) + 1 - len(f))
    for k in reversed(range(len(out))):
        x = v.pop()
        out[k] = x
        if x:
            for j, b in enumerate(f[:-1]):
                v[k + j] -= x * b
    return trim(out), trim(v)


def exact(a, f):
    q, r = divide(a, f)
    assert not r
    return q


def product(polys):
    t = (1,)
    for f in polys:
        t = multiply(t, f)
    return t


@cache
def phi(d):
    return tuple(int(k) for k in reversed(cyclotomic_poly(d, polys=True).all_coeffs()))


def powers(m, f):
    """Return x^m-1 modulo f."""
    assert m > 0 and len(f) > 1
    result = (1,)
    base = (0, 1)
    while m:
        if m % 2:
            result = divide(multiply(result, base), f)[1]
        m //= 2
        if m:
            base = divide(multiply(base, base), f)[1]
    return trim([result[0] - 1, *result[1:]])


def matrix_rows(a, b):
    """Matrix of multiplication by b mod a, in the monomial basis, transposed."""
    rows = []
    d = len(a) - 1
    assert len(b) <= d
    for _ in range(d):
        rows.append([*b, *([0] * (d - len(b)))])
        b = divide((0, *b), a)[1]
    return rows


def factors(rows):
    if not rows:
        return []
    s = smith_normal_form(Matrix(rows), domain=ZZ)
    return [abs(int(x)) for x in s.diagonal() if abs(x) != 1]


@cache
def block(m, j, ranks=False):
    """Output kernel rank and nonunit torsion factors in the j-th block."""
    assert m > 0 and j >= 0
    if not j:
        return 0, ()
    f = product((-1,) + (0,) * (i - 1) + (1,) for i in range(1, j + 1))
    g = product(phi(d) for d in range(1, j + 1) if m % d == 0)
    if ranks:
        f = multiply(f, (-1, 1))
    a = exact(f, g)
    if len(a) == 1:
        return len(g) - 1 - int(ranks), ()
    b = exact(powers(m, f), g)
    t = factors(matrix_rows(a, b))
    assert 0 not in t
    return len(g) - 1 - int(ranks), tuple(t)


def combine(factors):
    """Convert the factors of a direct sum to invariant factors."""
    out = []
    for new in factors:
        y = new
        row = []
        for x in reversed(out):
            h = gcd(x, y)
            row.append(x * y // h)
            y = h
        if y > 1:
            row.append(y)
        out = row[::-1]
    return out


def profile(m, r, ranks=False):
    data = [block(m, j, ranks) for j in range(r + 1)]
    kernel = sum(d for d, _ in data)
    torsion = combine(t for _, a in data for t in a)
    return kernel, torsion


def full(m, r, ranks=False):
    """Build the original observation map without using any polynomial reduction."""
    n = m * (r + 1)
    rows = [[0] * n for _ in range(n + (r + 1 if ranks else 0))]
    for j in range(r + 1):
        for i in range(m):
            col = m * j + i
            for k in range(r + 1):
                rows[m * k + (i + j * k) % m][col] = 1
            if ranks:
                rows[n + j][col] = 1
    return rows


def sharp_hole(m):
    """An integral response with prescribed ranks and sharp denominator m/gcd(m,2)."""
    assert m >= 3
    g = gcd(m, 2)
    d = m // g
    u = tuple(i // g for i in range(m))
    v = (u[-1], *u[:-1])
    y = tuple(2 * d - i - j for i, j in zip(u, v, strict=True))
    assert min(y) > 0
    x = v + y + u
    out = []
    for k in range(m):
        values = [sum(x[m * j + (i - j * k) % m] for j in range(3)) for i in range(m)]
        assert all(z >= 0 and z % d == 0 for z in values)
        out.append(tuple(z // d for z in values))
    assert out[:2] == [(2,) * m] * 2
    assert out[2] == tuple(2 + int(i == 3 % m) - int(i == 1) for i in range(m))
    assert all(sum(x[m * j : m * (j + 1)]) % d == 0 for j in range(3))
    # Compare independently with subgroup indices before and after the
    # desired output is appended as an additional generator.
    if m <= 10:
        vectors = full(m, 2)
        b = sum(out[:3], ())
        enriched = [a + [k] for a, k in zip(vectors, b, strict=True)]
        assert factors(vectors) == [d] + [0] * (g + 1)
        assert not any(factors(enriched))
    return d


def run():
    comparisons = 0
    for m in range(1, 13):
        for r in range(6):
            for ranks in (False, True):
                d, t = profile(m, r, ranks)
                assert factors(full(m, r, ranks)) == t + [0] * d, (m, r, ranks, d, t)
                comparisons += 1
    for m in range(3, 96):
        g = gcd(m, 2)
        M = m // g
        assert profile(m, 2) == (1 + g, [M])
        assert profile(m, 2, True) == (g - 1, [M, M, m])
    # Small and large periods with least prime divisor greater than r.
    for m, r in ((5, 4), (77, 6), (143, 9), (1009**12, 7)):
        for ranks in (False, True):
            d, t = profile(m, r, ranks)
            assert d == r * (not ranks)
            assert t == [m] * (r * (r - 1 + 2 * int(ranks)) // 2)
    exact = []
    for m, r in (
        (3, 2),
        (4, 2),
        (9, 2),
        (12, 3),
        (6, 4),
        (8, 5),
        (21, 6),
        (60, 7),
        (210, 8),
        (1009**12, 7),
    ):
        for ranks in (False, True):
            d, t = profile(m, r, ranks)
            exact.append(
                {
                    "period": m,
                    "slots": r,
                    "with_ranks": ranks,
                    "kernel": d,
                    "ones": m * (r + 1) - d - len(t),
                    "nonunits": sorted(Counter(t).items()),
                }
            )
    return {
        "direct_comparisons": comparisons,
        "denominators": [[m, sharp_hole(m)] for m in range(3, 33)],
        "profiles": exact,
    }
