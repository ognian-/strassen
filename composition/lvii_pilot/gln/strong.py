"""Integral filtered-module checks on the twenty middle coordinates."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, pairwise
from math import prod

from . import crystal as c
from .ramified import Truncation

EDGES = ("24", "25", "34", "35", "12", "13", "14", "15", "23", "45")
B = (
    (1, 0, 0, 0, 0),
    (0, 1, 0, 0, 0),
    (0, 0, 1, 0, 0),
    (0, 0, 0, 1, 0),
    (-1, -1, 0, 0, -1),
    (0, 0, -1, -1, -1),
    (0, 1, 0, 1, 1),
    (1, 0, 1, 0, 1),
    (0, 0, 0, 0, 1),
    (-1, -1, -1, -1, -1),
)
Z = B + tuple(tuple(-j for j in v) for v in B)
HALF = tuple(frozenset(map(int, "0" + s)) for s in EDGES)
PTS = HALF + tuple(frozenset(range(6)) - t for t in HALF)
SIGNS = tuple(c.sign(t, 3) for t in PTS)
W = tuple(PTS.index(c.toggle(t, 3)) for t in PTS)


def basis_check():
    assert set(PTS) == set(c.labels(3))
    assert SIGNS == (1, -1, -1, 1, 0, 0, 0, 0, 0, 0, -1, 1, 1, -1, 0, 0, 0, 0, 0, 0)
    assert c.sp.Matrix(B[:4] + (B[8],)).det() == 1
    assert c.sp.Matrix(B[4:]).rank() == 4
    for a in c.face(3):
        for col in zip(*Z):
            assert not sum(v for s, v in zip(PTS, col) if a <= s)


def spectrum(t):
    """pi^16=p with p=101. Rational lifts of residue units, with reciprocals."""
    half = list(
        map(Fraction, (2, 3, 1 / Fraction(3), 1 / Fraction(2), 4, 5, 6, 7, 8, 9))
    )
    values = half + [1 / u for u in half]
    return [
        (4 + t * z, u if t else u * Fraction(5) ** z) for z, u in zip(SIGNS, values)
    ]


def prior(t, p):
    tags, f = {}, {}
    for pt in c.labels(3):
        b = tags.setdefault(frozenset((pt, c.toggle(pt, 3))), len(tags) + 1)
        f[pt] = (4 + t * c.sign(pt, 3), Fraction(1 + b * p))
    return [f[s] for s in PTS]


def faces(spec):
    return [
        (
            sum(v for s, (v, _) in zip(PTS, spec) if a <= s),
            prod(u for s, (_, u) in zip(PTS, spec) if a <= s),
        )
        for j in (0, 1, 2)
        for a in map(frozenset, combinations(range(6), j))
    ]


def expected(level, a):
    b = level - abs(a)
    return (
        [0] * 5
        + [b] * 4
        + [level]
        + [level + b] * 3
        + [2 * level] * 2
        + [2 * level + b] * 3
        + [3 * level] * 2
    )


def bounds(level, a):
    """Dual constraints on Laplace expansions. Verify all polygon ordinates."""
    b, t = level - abs(a), abs(a)
    assert b > 0
    bounds = [0] * 21
    for s, w, a1, a2, b1, b2 in [
        (b, b, 0, 0, 0, 0),
        (level, b, 0, 0, 0, 0),
        (level + b, 2 * b, b, 0, 0, 0),
        (2 * level, 2 * b, b, 0, t, 0),
        (2 * level + b, 3 * b, 2 * b, b, t, 0),
        (3 * level, 3 * b, level + b, b, t, t),
    ]:
        for j, (alpha, beta) in enumerate([(s, 0), (a1, b1), (a2, b2), (0, 0)]):
            assert j * (level + t) >= s - alpha
            assert j * level >= s - alpha - beta
            assert j * b >= w - alpha
        for r in range(21):
            loss = 4 * (s - w) + 5 * (s + a1 + a2) + 4 * (b1 + b2)
            bounds[r] = max(bounds[r], r * s - loss)
    assert [y - x for x, y in pairwise(bounds)] == expected(level, a)
    return bounds


def moments(dvr, spec, steps):
    """Normalized columns. At −1 we include p times the inverse operator."""
    return [
        [
            dvr.term(j * v + (dvr.e if j < 0 else 0), x * u**j)
            for j in steps
            for x in row
        ]
        for (v, u), row in zip(spec, Z)
    ]


def summary(matrix, dvr):
    profile = dvr.smith(matrix)
    assert profile[-1] < dvr.precision
    return {"length": sum(profile), "depth": profile[-1], "exponents": profile}


def paired(t):
    dvr = Truncation(101, 16, 32)
    spec = spectrum(t)
    assert faces(spec) == faces(spectrum(0))
    assert (
        len({(v, u.numerator * pow(u.denominator, -1, dvr.p) % dvr.p) for v, u in spec})
        == 20
    )
    if t:
        assert [spec[j] for j in W] == spectrum(-t)
    a = summary(moments(dvr, spec, range(4)), dvr)
    assert a["exponents"] == expected(4, t)
    # The two extra blocks test both inclusions for strong divisibility.
    assert summary(moments(dvr, spec, [-1, 0, 1, 2, 3, 4]), dvr) == a
    assert bounds(4, t)[20] == a["length"]
    smallest = 4 - abs(t)
    need = 3 * smallest + 8
    q = []
    for (v, u), (w, y), row in zip(spec, spec[10:], B):
        assert v + w == 8 and u * y == 1
        q.append(
            [dvr.term(0, x) for x in row]
            + [dvr.sub(dvr.term(v, x * u), dvr.term(w, -x * y)) for x in row]
        )
    assert sum(dvr.smith(q)) == need
    a["trace_determinant_order"] = need
    return a


def run():
    basis_check()
    panels = {str(t): paired(t) for t in range(-3, 4)}
    for t in (1, 2, 3):
        assert panels[str(t)]["exponents"] == panels[str(-t)]["exponents"]
    counts = Counter()
    for level in range(1, 21):
        for t in range(level):
            a = bounds(level, t)
            assert a[-1] == 30 * level - 10 * t
            counts["polygons"] += 1
    old = []
    for p in (101, 3, 2):
        r = Truncation(p, 16, 128)
        for t in (-3, 3):
            spec = prior(t, p)
            forward = summary(moments(r, spec, range(20)), r)
            both = summary(moments(r, spec, range(-1, 20)), r)
            assert both["length"] < forward["length"]
            old.append(
                {"p": p, "t": t, "seed_forward": forward, "with_scaled_inverse": both}
            )
    return {
        "free_at_101": panels,
        "controls": old,
        "bounds": dict(counts),
        "order": list(EDGES),
    }
