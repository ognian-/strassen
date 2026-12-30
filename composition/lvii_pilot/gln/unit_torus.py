"""Exact Laurent identities and two controls for the fixed face products."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import prod

from . import strong as s


def bases():
    """Complementary minors in the determinant [B, diag(S) B]."""
    m = {
        a: int(s.c.sp.Matrix([s.B[j] for j in a]).det())
        for a in combinations(range(10), 5)
    }
    for a, d in m.items():
        b = tuple(j for j in range(10) if j not in a)
        if d and m[b]:
            assert abs(d * m[b]) == 1
            yield a, (-1) ** (sum(a) + 35) * d * m[b]


def determinant():
    total, mult = Counter(), Counter()
    for a, d in bases():
        for signs in product((-1, 1), repeat=5):
            exponents = tuple(
                sum(h * s.B[i][j] for i, h in zip(a, signs, strict=True))
                for j in range(5)
            )
            total[exponents] += d
            mult[exponents] += 1
    assert not any(total.values())
    assert Counter(mult.values()) == {2: 360, 6: 120, 12: 72}
    return {
        "terms": mult.total(),
        "monomials": len(total),
        "multiplicities": dict(Counter(mult.values())),
    }


def expansion(a, b):
    d = Counter()
    for i, x in a.items():
        for j, y in b.items():
            d[tuple(u + v for u, v in zip(i, j, strict=True))] += x * y
    return d


def combine(*terms):
    d = Counter()
    for f, k in terms:
        for i, x in f.items():
            d[i] += k * x
    return Counter({j: x for j, x in d.items() if x})


def cubic():
    f = []
    for i in "12345":
        a = Counter()
        for edge, row in zip(s.EDGES, s.B, strict=True):
            if i in edge:
                a[row] += 1
                a[tuple(-x for x in row)] -= 1
        f.append(a)
    linear = combine(*[(v, 1) for v in f])
    square = combine(*[(expansion(v, v), 1) for v in f])
    cube = combine(*[(expansion(v, expansion(v, v)), 1) for v in f])
    a = expansion(linear, expansion(linear, linear))
    b = expansion(linear, square)
    assert a and b and cube
    assert not combine((a, 1), (b, -6), (cube, 8))
    return [len(combine((v, 1))) for v in (a, b, cube)]


def leading_coefficients():
    weights = list(bases())
    assert len(weights) == 72
    result = []
    for t in (3, -3, 0):
        v = s.spectrum(t)
        x = []
        for (z, u), (w, y) in zip(v[:10], v[10:], strict=True):
            x.append((z <= w) * u + (w <= z) * y)
        d = sum(
            d * prod(x[i] for i in a)
            for a, d in weights
            if t == 0 or sum(i < 4 for i in a) == 3
        )
        result.append(d.numerator * pow(d.denominator, -1, 101) % 101)
    assert result == [17, 23, 80]
    return result


def modified(t, p=101, x=2, y=2, z=3):
    assert abs(t) == 3 and p % 2
    r = Fraction(1 + 8 * p, 1 + 7 * p)
    v = s.prior(t, p)
    assert v[11][1] / v[1][1] == r and v[2][1] / v[12][1] == r
    g = list(map(Fraction, (x, y, -y / r, r / (x * y * y), z)))
    if t < 0:
        h = 1 / (g[0] * g[3])
        g = [a * h**b for a, b in zip(g, (1, -1, -1, 1, 0), strict=True)]
    return [
        (v0, u * prod(a**b for a, b in zip(g, row, strict=True)))
        for row, (v0, u) in zip(s.Z, v, strict=True)
    ]


def symmetry():
    p = 101
    v = modified(3, p)
    w = modified(-3, p)
    assert s.faces(v) == s.faces(s.prior(3, p)) == s.faces(w)
    action = [
        s.W[i] if i % 10 in (0, 3) else (i + 10) % 20 if i % 10 in (1, 2) else i
        for i in range(20)
    ]
    assert [v[j] for j in action] == w
    vals = [(v0, u.numerator * pow(u.denominator, -1, p) % p) for v0, u in v]
    assert len(set(vals)) == 20
    # Some old minimum support no longer meets the filtered step.
    for half in combinations(range(10), 4):
        a = half + tuple(i + 10 for i in half)
        if s.c.sp.Matrix([s.Z[i] for i in range(20) if i not in a]).rank() != 4:
            continue
        if s.c.sp.Matrix([s.Z[action[i]] for i in range(20) if i not in a]).rank() == 5:
            break
    else:
        raise AssertionError("no changed support")
    return {
        "permutation": action,
        "residue_units": [v[1] for v in vals],
        "support": [int(i) for i in a],
    }


def at_two():
    v = s.prior(3, 2)
    a = [int(u) for _, u in v]
    pairs = [u * y for u, y in zip(a[:10], a[10:], strict=True)]
    assert pairs[:4] == [247, 255, 255, 247]
    assert sorted(pairs[4:]) == [99, 155, 203, 243, 275, 483]
    assert all(a[i] < a[i + 10] for i in range(4, 8))
    return {"old_units": a, "products": pairs}


def run():
    return {
        "cubic_support_sizes": cubic(),
        "determinant": determinant(),
        "control_coefficients": leading_coefficients(),
        "p101": symmetry(),
        "p2": at_two(),
    }
