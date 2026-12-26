"""A coefficient test for the full uncolored degree-seven obstruction."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from math import lcm

from sympy import Matrix

from ..fiftythree._rings import bracket, derivative, forget, letter, total, trace

# Hub 1. Two stem and three bracket labels in the polarized test suffice.
# Keep one additional label of each kind for a conjugating meridian.
STEMS = (0, 5, 6)
BRANCHES = (2, 3, 4, 7)
HUB = 1
PATTERNS = tuple(
    tuple(map(int, t))
    for t in ("0001213", "0010122", "0010123", "0010213", "0012123", "0012134")
)
L, K = PATTERNS[1:3]
SIX = tuple(tuple(map(int, t)) for t in ("001212", "001234"))


def T(i):
    return bracket(letter(HUB), letter(i))


def pair(s, i):
    return bracket(letter(s), total((1, T(i)), (-1, T(2))))


def cubic(names):
    d = total(*[(1, pair(s, i)) for s, i in names])
    a = Counter(names)
    for s, i in names:
        a[s, 2] -= 1
    return d, a


def signal(s=0):
    return trace(bracket(letter(s), T(2)), bracket(T(2), T(3)))


def coordinates(U, keys=PATTERNS):
    return tuple(U.get(k, 0) for k in keys)


def verify_span(basis, keys):
    change = Matrix([coordinates(g, keys) for g in basis])
    inv = change.inv()
    denominator = lcm(*(x.q for x in inv))
    transform = [list(map(int, r)) for r in (inv * denominator).tolist()]

    def check(v):
        w = coordinates(v, keys)
        coeff = [
            sum(x * y for x, y in zip(w, col, strict=True))
            for col in zip(*transform, strict=True)
        ]
        assert total(*zip(coeff, basis, strict=True), (-denominator, v)) == {}

    return check, int(change.det()), [list(map(int, r)) for r in change.tolist()]


def span():
    d = pair(0, 3)
    v = trace(d, d)
    cols = [forget(signal())] + [
        forget(derivative(v, i, j)) for i, j in [(0, 1), (0, 2), (0, 4), (1, 0), (1, 2)]
    ]
    check, det, chart = verify_span(cols, PATTERNS)
    assert coordinates(cols[0]) == (0, 0, -1, 0, 0, 0)
    lower = verify_span([forget(v), forget(trace(d, pair(5, 3)))], SIX)
    return (check, det, chart), lower


def square(z):
    return sum(t * t for t in z)


def compare(a, v):
    c = {i: sum(a[s, i] for s in STEMS) for i in BRANCHES}
    H = square(a.values())
    J = square(c.values())
    assert coordinates(forget(v), SIX) == (-4 * H, -2 * (J - H))
    seen = {}

    def w(s, i):
        r = a[s, i]
        return 2 * r * (c[i] - r), 2 * r * r

    for x, y in product(range(8), repeat=2):
        if x == y:
            continue
        d = forget(derivative(v, x, y))
        if x in STEMS and y in BRANCHES:
            test = w(x, y)
        elif x in STEMS and y == HUB:
            test = tuple(map(sum, zip(*(w(x, i) for i in BRANCHES), strict=True)))
        elif (x == HUB and y in BRANCHES) or (y == HUB and x in BRANCHES):
            i = y if x == HUB else x
            test = tuple(-sum(t) for t in zip(*(w(s, i) for s in STEMS), strict=True))
        else:
            test = (0, 0)
        assert coordinates(d, (K, L)) == test
        seen[x, y] = d

    def pure(i, j):
        return coordinates(total((1, seen[i, j]), (1, seen[j, i])))

    for i, j in combinations(BRANCHES, 2):
        q = square(a[s, i] - a[s, j] for s in STEMS)
        assert pure(i, j) == (0, 0, 0, 0, 2 * q, 0)
    for s, t in combinations(STEMS, 2):
        q = square(a[s, i] - a[t, i] for i in BRANCHES)
        assert pure(s, t) == (0, 0, 0, 0, -4 * q, 2 * q)
    for s, i in product(STEMS, BRANCHES):
        k, l = w(s, i)
        assert pure(s, i)[:4] == (-l, l, k, l)
    return seen


def spanning():
    v = list(product(STEMS[:2], BRANCHES[1:3]))
    yield from ((a,) for a in v)
    yield from combinations_with_replacement(v, 2)


def run(times, inputs):
    (test, det, chart), (low, det0, chart0) = span()
    n = high = 0
    cases = []
    for names in spanning():
        d, a = cubic(names)
        v = trace(d, d)
        low(forget(v))
        basis = compare(a, v)
        for h in basis.values():
            test(h)
        n += len(basis)
        high += sum(bool(h) for h in basis.values())
        cases.append([names, coordinates(forget(v), SIX)])
    return {
        "lower": [SIX, chart0, det0],
        "upper": [PATTERNS, chart, det],
        "vectors": cases,
        "checks": [n, high],
    }
