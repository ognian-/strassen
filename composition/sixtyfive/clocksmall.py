"""Finite integer certificates for two clocks at arbitrary positive delays."""

from math import comb

from ._write import emit


# Arithmetic in Z[r], coefficients from the constant upwards.
def add(*polys):
    out = [0] * max(map(len, polys))
    for poly in polys:
        for i, x in enumerate(poly):
            out[i] += x
    return out


def scale(a, k):
    return [k * c for c in a]


def mul(*polys):
    a = [1]
    for b in polys:
        t = [0] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                t[i + j] += x * y
        a = t
    return a


def power(a, n):
    return mul(*([a] * n))


L = [1, 1]
M = [1, 1, 1]
BASES = ([1], M, mul(L, L), mul(M, M), mul(M, L, L), power(L, 4))
PAIRS = ((0, 1, 2), (1, 3, 4), (2, 4, 5))
# First gap, second gap, alpha*6, beta*6, bound u/v on r, separation.
CASES = (
    (1, 1, 0, 0, 4, 5, 2),
    (1, 2, 2, 0, 4, 5, 2),
    (1, 3, 4, 0, 4, 5, 2),
    (2, 1, -2, 0, 4, 5, 2),
    (2, 2, -1, 0, 4, 5, 2),
    (3, 1, -5, 0, 13, 20, 2),
    (3, 1, -6, 1, 4, 5, 3),
)


def linear(*terms):
    return [add(*(scale(a[i], v) for a, v in terms)) for i in range(len(terms[0][0]))]


def quadratic(a, b):
    """Multiply two sequences of coefficients at 1, M, L^2."""
    out = [[0] for _ in BASES]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            k = PAIRS[i][j]
            out[k] = add(out[k], mul(x, y))
    return out


def forms(b, d, alpha, beta):
    """Return sequences for 144*N^2*L times the conic and the weighted square."""
    width = b + d

    def entry(i):
        h = power(L, width - i)
        return [h, mul(h, [-2, -1], power(M, i + 2)), mul(h, power(L, 2 * i + 5))]

    x, y, z = (entry(i) for i in (0, b, width))
    q = linear((x, -d * d), (z, b * b), (y, d * d - b * b))
    c = linear((x, 2 * d), (z, 2 * b), (y, -2 * width))
    ny = linear((y, b * d * width))
    f = linear(
        (quadratic(ny, c), 8),
        (quadratic(c, c), 1),
        (quadratic(q, q), -4),
    )
    g = linear((ny, 6), (q, alpha), (c, beta))
    return [mul([36, 36], p) for p in f], [mul([0, 0, 4], p) for p in quadratic(g, g)]


def differences(terms):
    """Initial values after successive shifts minus the six geometric ratios."""
    for ratio in BASES:
        yield add(*terms)
        terms = [
            mul(x, add(y, scale(ratio, -1))) for x, y in zip(terms, BASES, strict=True)
        ]
    assert not any(add(*terms))


def positive(poly, u, v):
    """Check 0 < r <= u/v via r=u*x/(v*(1+x)), including the limit."""
    n = len(poly) - 1
    coeff = [
        sum(poly[i] * u**i * v ** (n - i) * comb(n - i, j - i) for i in range(j + 1))
        for j in range(n + 1)
    ]
    assert min(coeff) >= 0 and coeff[-1] > 0
    return next(i for i, c in enumerate(coeff) if c)


def conic(case):
    b, d, a, beta, u, v, ratio = case
    f, g = forms(b, d, a, beta)
    lower = linear((f, 5), (g, -4))
    upper = linear((g, 4 * ratio), (f, -5))
    orders = [[positive(p, u, v) for p in differences(t)] for t in (lower, upper)]
    return {"case": case, "orders": orders}


def residues(m):
    """F at depth two with a certified periodic tail modulo 32."""
    den = mul([1, -4 * m - 1, 4 * m * m + 2 * m, -m * m], [1, -2 * m - 1])
    out = []
    for i in range(48):
        val = 1 if i == 0 else -m if i == 1 else 0
        val -= sum(out[i - j] * den[j] for j in range(1, min(i, 4) + 1))
        out.append(val % 32)
    assert out[8:12] == out[40:44]
    return out


def pairs(a):
    f = residues(2**a)
    g = residues(2 ** (a + 2))
    left = {(f[i + 2], f[i + 3]) for i in range(40) if f[i] == 0}
    right = {(g[i + 2], g[i + 3]) for i in range(40) if g[i + 5] == 0}
    ((u, v),) = left
    ((x, y),) = right
    assert u % 2 == y % 2 == 0
    error = (u // 2 * (y // 2) - v * x) % 16
    assert error
    return (a, u, v, x, y, error)


def run():
    return {
        "conic": [conic(c) for c in CASES],
        "depth_two": [pairs(a) for a in range(1, 6)],
    }


if __name__ == "__main__":
    emit(run)
