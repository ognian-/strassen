"""First-return, sign and point-count tests on the six-label family."""

from collections import Counter
from itertools import combinations, product
from math import prod

from . import segre as s


def chi(x, p):
    r = pow(x % p, (p - 1) // 2, p)
    return r if r <= 1 else r - p


def count(roots, p):
    """Unordered pairs over F_p including conjugate pairs and infinity."""
    assert p > 3 and len(roots) == len({int(i) % p for i in roots}) == 6
    f = [prod(x - i for i in roots) % p for x in range(p)] + [1]
    pts = [i for i in range(p + 1) if f[i]]
    d = len(pts)
    d2 = p * p - 5
    assert d == p - 5
    A = sum(chi(v, p) for v in f)
    nr = next(i for i in range(p) if chi(i, p) == -1)
    # Independent trace over F_p(sqrt(nr)) via the norm on each factor.
    B = 1 + sum(
        chi(prod((a - i) ** 2 - nr * b * b for i in roots), p)
        for a, b in product(range(p), repeat=2)
    )
    b = (A * A + B) // 2
    table = Counter()
    for x, y in combinations(pts, 2):
        disc = 1 if y == p else (x - y) ** 2
        k = f[x] * f[y] * pow(disc, -3, p) % p
        table[k, 1] += 1
    for u, v in product(range(p), repeat=2):
        disc = u * u - 4 * v
        if chi(disc, p) != -1:
            continue
        k = prod(x * x + u * x + v for x in roots) * pow(disc, -3, p) % p
        table[k, -1] += 1
    assert all(0 < k < p for k, _ in table) and 2 * table.total() == d * d - 2 * d + d2
    sym = sum(chi(k, p) * n for (k, _), n in table.items())
    ext = d + sum(chi(k, p) * sign * n for (k, sign), n in table.items())
    assert sym == A * A - b and ext == b
    # Count the actual tau fibres, including the singular nonzero values.
    O = 2 * sum(table[pow(t, -2, p), 1] for t in range(1, p))
    Z = sum(table[pow(t, -2, p), sign] for t in range(1, p) for sign in (-1, 1))
    anchor = sum(
        1 for t in range(1, p) for i in pts if i != p and f[i] * t * t % p == 1
    )
    assert O == d * d - 2 * d + A * A
    assert Z == (d * d - 2 * d + d2) // 2 + sym
    assert anchor == d + A - 2
    return {
        "prime": p,
        "A": A,
        "B": B,
        "a": -A,
        "b": b,
        "O": O,
        "Z": Z,
        "infinity": anchor,
        "symmetric": sym,
        "exterior": ext,
        "histogram": [[table[k, 1], table[k, -1]] for k in range(1, p)],
    }


def reflected():
    p = 11
    roots = (0, 1, 2, 3, 4, 6)
    other = tuple(5 * pow(i - 9, -1, p) % p for i in roots)
    a, b = count(roots, p), count(other, p)
    assert a["a"] == -4 and b["a"] == 4 and a["infinity"] == 8 and b["infinity"] == 0
    assert all(
        a[k] == b[k] for k in ("b", "O", "Z", "histogram", "symmetric", "exterior")
    )
    # Even the bracket scale agrees after this change of variable.
    for m in s.M:
        assert (
            prod(roots[i] - roots[j] for i, j in m) % p
            == prod(other[i] - other[j] for i, j in m) % p
        )
    return {"roots": [roots, other], "first": a, "second": b}


def tangent_points(x, p):
    """Count in the tangent hyperplane by unique projective representatives."""
    assert all((x[i] + x[j]) % p for i, j in s.EDGES)
    i, j = next((i, j) for i, j in s.EDGES if (x[i] - x[j]) % p)
    a = [t % p for k, t in enumerate(x) if k not in (i, j)]
    u = pow(x[i] - x[j], -1, p)
    total = 0
    for lead in range(4):
        for v in product(range(p), repeat=3 - lead):
            w = (0,) * lead + (1,) + v
            first = (sum(w) * x[j] - s.dot(a, w)) * u % p
            values = w + (first, (-first - sum(w)) % p)
            total += int(
                (sum(y * y for y in values) ** 2 - 4 * sum(y**4 for y in values)) % p
                == 0
            )
    return total


def example(g, primes):
    x = s.normal(s.additive(s.chart(g)))
    r, d = s.branch(s.chart(g))
    roots = [int(k) for k in r]
    assert list(r) == roots
    panels = []
    for p in primes:
        c = count(roots, p)
        points = tangent_points(x, p)
        assert points == 1 + p * p + c["b"]
        c["singular_points_total"] = points
        c["resolved_points_total"] = points + 16 * p
        panels.append(c)
    return {"g": g, "roots": roots, "d": str(d), "panels": panels}


def period_two(roots, p):
    """Squarefree degree-20 exact-period polynomial and its cost values."""
    from sympy import Matrix, Poly, symbols

    z = symbols("z")

    def poly(a):
        return Poly(a, z, modulus=p)

    def value(a, b):
        return prod(a - r * b for r in roots)

    f = value(poly(z), poly(1))
    den = f.diff()
    num = poly(z) * den - 6 * f
    # N is the degree-five pair (-F_Y,F_X).
    terms = [
        prod(num - r * den for j, r in enumerate(roots) if i != j) for i in range(6)
    ]
    second = sum(r * t for r, t in zip(roots, terms, strict=True))
    h = second - poly(z) * sum(terms)
    assert h.degree() == 26 and h.rem(f).is_zero
    h = h.exquo(f).monic()
    assert h.gcd(h.diff()).degree() == h.gcd(f).degree() == 0
    value_at = (f * value(num, den) * ((6 * f) ** 6).invert(h)).rem(h)
    assert value_at.gcd(h).degree() == 0
    # Linear dependence in F_p[z]/h obtains the exact minimum polynomial.
    prev = {}
    acc = poly(1)
    for i in range(11):
        a, b = acc, poly(z**i)
        while not a.is_zero and a.degree() in prev:
            c, d = prev[a.degree()]
            x = int(a.LC())
            a, b = a - x * c, b - x * d
        if a.is_zero:
            break
        c = pow(int(a.LC()), -1, p)
        prev[a.degree()] = (c * a, c * b)
        acc = (acc * value_at).rem(h)
    assert a.is_zero and b.degree() <= 10 and b.monic().gcd(b.diff()).degree() == 0
    # The characteristic polynomial over the reduced period ring counts
    # the number of ordered points above each critical value.
    matrix = Matrix(
        [
            [int(w.nth(j)) for j in range(20)]
            for w in ((value_at * poly(z**i)).rem(h) for i in range(20))
        ]
    )
    char = poly(matrix.charpoly(z).as_expr())
    counts = {k // 2: m.degree() for m, k in char.sqf_list()[1]}
    assert all(k % 2 == 0 for m, k in char.sqf_list()[1])
    assert (
        sum(counts.values()) == b.degree()
        and sum(k * v for k, v in counts.items()) == 10
    )
    assert b.monic() == char.sqf_part().monic()
    return {
        "prime": p,
        "period_two": [int(v) % p for v in h.all_coeffs()],
        "cycles_per_value": counts,
        "critical": [int(v) % p for v in b.monic().all_coeffs()],
    }


def run():
    data = [example(s.EXAMPLES[0], (23, 53)), example(s.EXAMPLES[1], (17, 37, 41))]
    periods = [period_two(x["roots"], p) for x in data for p in (101, 107)]
    assert [len(v["critical"]) - 1 for v in periods] == [10, 10, 7, 10]
    return {
        "examples": data,
        "twist": reflected(),
        "periods": periods,
    }
