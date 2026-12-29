"""Conormal determinants, component averaging and auxiliary punctures on the crossed cover."""

from fractions import Fraction
from itertools import combinations, product

from . import descent as d
from .excursion import times
from .isolate import C, alpha_dual, norm, sign

FIXED = tuple(x for x in C if alpha_dual(x) == x)


def ad(A):
    """Signed permutation on the exterior square, in lexicographic order."""
    pairs = list(combinations(range(1, 9), 2))
    loc = {x: i + 1 for i, x in enumerate(pairs)}
    M = []
    for i, j in pairs:
        u, v = A[i - 1], A[j - 1]
        s = -1 if (u * v < 0) ^ (abs(u) > abs(v)) else 1
        M.append(s * loc[tuple(sorted((abs(u), abs(v))))])
    return tuple(M)


def characteristic(M, X):
    """Evaluate det(1-X M) by signed cycles."""
    refs = dict(enumerate(M, 1))
    v = 1
    while refs:
        y = next(iter(refs))
        w = 1
        while y in refs:
            y = refs.pop(y)
            w *= X if y > 0 else -X
            y = abs(y)
        v *= 1 - w
    return v


def valuation(x):
    assert isinstance(x, int) and x
    return (x & -x).bit_length() - 1


def average(values):
    return sum(values, Fraction()) / len(C)


def arithmetic(g, h, p=17):
    # One step, h separate conormal summands. Only after a full turn around
    # their permutation does the one-block determinant apply.
    x = p**h
    D = [characteristic(ad(d.image(g, h, i)), x) for i in C]
    A = [characteristic(ad(d.image(g, h, i, True)), x) for i in C]
    assert D == A and min(D) > 0
    assert {D[j]: characteristic(ad(d.image(g, h, j)), Fraction(1, x)) for j in C} == {
        z: Fraction(z, x**28) for z in D
    }
    for i in C:
        # Component perturbation of Frobenius with common marked fibre
        T = d.mul(d.C(norm(i, h)), d.image(g, h, 0))
        assert d.image(g, h, i) in d.both(T)
    coeff = []
    for l in FIXED:
        s = average([D[i] * sign(l, i) for i in C])
        assert s.denominator == 1
        coeff.append(s.numerator)
    recover = [
        sum(a * sign(c, l) for l, a in zip(FIXED, coeff, strict=True)) for c in C
    ]
    assert recover == D
    return {
        "by_class": [D[i] for i in d.LABELS],
        "characters": coeff,
        "v2": [valuation(a) if a else None for a in coeff],
        "regular_v2": valuation(D[0]),
    }


def add(P, n):
    return ((P[0] + n) % 17, P[1])


def section(t):
    x = t
    for v in [add(d.tm(t, t), -3), add(t, -2), add(t, -3)]:
        x = d.tm(x, v)
    return x


def punctures():
    # One representative for each nonrational conjugate pair t in F_289.
    # Record every degree-two point upstairs, including the two nonrational
    # roots over each rational t. A prime of C2 can have smaller base degree.
    rational = []
    records = {}
    classes = {}
    for c in product(range(17), repeat=2):
        t = d.tm((0, 1), d.tm(c, c))
        if not (1 <= t[1] <= 8) or t == (0, 1):
            continue
        classes.setdefault(t, (d.quartic(c, 1), d.quartic(c, 13), 1))
    roots = {}
    for w in product(range(17), repeat=2):
        roots.setdefault(d.tp(w, 3), []).append(w)
    for t in product(range(17), range(9)):
        x, y = t
        f = section(t)
        if f == (0, 0):
            continue
        if y and t not in classes:
            assert d.legendre(*t) == 1
            g = tuple(int(d.legendre(x, y + i) == 16) for i in (-1, 1)) + (0,)
            classes[t] = g
        elif not y:
            # Base Frobenius g r squares to g theta(g) r^2.
            g = (int(pow(x * x - 3, 8, 17) == 16), 0, int(pow(x, 8, 17) == 16))
            classes[t] = times(g, d.theta(g))
        for w in roots.get(f, []):
            if not y and not w[1]:
                rational.append([x, w[0]])
                continue
            if not y and w[1] > 8:
                continue
            label = classes[t]
            key = tuple(d.tr(d.image(label, 2, i)) ** 2 for i in d.LABELS)
            records.setdefault(key, []).append([t, w])
    assert len(rational) == 14
    assert [(t, w) for t, w in records[64, 0, 0, 0] if t == (0, 7) and w == (8, 0)]
    assert section((0, 3)) not in roots
    return {
        "rational": rational,
        "quadratic": {
            str(list(k)): {"count": len(v), "sample": v[:2]}
            for k, v in sorted(records.items())
        },
        "quadratic_closed_count": sum(map(len, records.values())),
    }


def run():
    y = arithmetic(d.ONE, 1)
    q = 17
    assert y["characters"] == [(1 - q**2) ** 6 * (1 + q**2) ** 8, 0, 0, 0]
    z = arithmetic((0, 0, 1), 2)
    U = q * q
    D0 = (1 - U) ** 28
    D1 = (1 - U) ** 12 * (1 + U) ** 16
    assert z["by_class"] == [D0, D1, D1, D1]
    assert z["v2"] == [74] * 4 and z["regular_v2"] == 140
    assert [valuation(D0), valuation(D1)] == [140, 76]
    c = arithmetic((2, 2, 1), 2)
    assert c["by_class"] == [D1, D0, D1, D1]
    # Check every abstract local label in both degrees.
    for h, g in product((1, 2), d.G):
        M = arithmetic(g, h)
        assert M["characters"][0] > 0
        if h == 1:
            assert M == y
    return {
        "points": punctures(),
        "fixed_characters": FIXED,
        "rational": y,
        "quadratic": z,
        "quadratic_second": c,
        "calibration": [(1 - 5) ** 3, str((1 - Fraction(1, 5)) ** 3)],
    }
