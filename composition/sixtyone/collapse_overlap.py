"""LXI. Native simplicial checks of the higher-overlap signs."""

from fractions import Fraction
from functools import cache
from itertools import combinations
from math import factorial

Q = Fraction


def faces(row):
    for i, x in enumerate(row):
        yield (-1) ** i, x, row[:i] + row[i + 1 :]


def restrict(row, x):
    return () if x in row else tuple(t - int(t > x) for t in row)


def defect(k, a, b):
    # Whitney integral of the wedge, then the front/back cup.
    n, m = len(a) - 1, len(b) - 1
    common = set(a).intersection(b)
    value = Q()
    if len(common) == 1:
        (x,) = common
        # Put the shared vertex last on the left and first on the right.
        perm = tuple(t for t in a if t != x) + (x,) + tuple(t for t in b if t != x)
        inv = sum(u > v for u, v in combinations(perm, 2))
        value = Q(
            (-1) ** (inv + n - a.index(x) + b.index(x)) * factorial(n) * factorial(m),
            factorial(k + 1),
        )
    return value - int(a == tuple(range(n + 1)) and b == tuple(range(n, k + 1)))


def homotopy(p, a, b):
    if p in a and len(a) > 1:
        yield (-1) ** a.index(p), tuple(x for x in a if x != p), b
    if a == (p,) and p in b and len(b) > 1:
        # Expand the constant left factor in the basis of all Whitney vertices.
        yield (-1) ** b.index(p), None, tuple(x for x in b if x != p)


def center(k, charts):
    return charts[0] % (k + 1)


@cache
def fill(k, charts, a, b):
    if not a or not b:
        return Q()
    assert len(a) + len(b) - 2 == k + len(charts)
    if not charts:
        return defect(k, a, b)
    p = center(k, charts)
    value = Q()
    for sign, aa, bb in homotopy(p, a, b):
        for left in (aa,) if aa else ((x,) for x in range(k + 1)):
            value += sign * (
                horizontal(k, charts, left, bb) - boundary(k, charts, left, bb)
            )
    return (-1) ** (len(charts) - 1) * value


def boundary(k, charts, a, b):
    if not k:
        return Q()
    return sum(
        sign * fill(k - 1, charts, restrict(a, x), restrict(b, x))
        for sign, x, _ in faces(tuple(range(k + 1)))
    )


def horizontal(k, charts, a, b):
    if len(charts) == 1:
        return defect(k, a, b)
    return sum(sign * fill(k, tail, a, b) for sign, _, tail in faces(charts))


def exterior(k, a):
    for x in range(k + 1):
        if x not in a:
            yield (-1) ** sum(y < x for y in a), tuple(sorted(a + (x,)))


def compare(k, charts, a, b):
    first = boundary(k, charts, a, b)
    left = sum(sign * fill(k, charts, aa, b) for sign, aa in exterior(k, a))
    right = (-1) ** (len(a) - 1) * sum(
        sign * fill(k, charts, a, bb) for sign, bb in exterior(k, b)
    )
    wanted = horizontal(k, charts, a, b)
    assert first - (-1) ** len(charts) * (left + right) == wanted
    return tuple(map(str, (first, left, right, wanted)))


def records():
    rows = []
    for n in range(1, 9):
        charts = tuple(range(n))
        top = tuple(range(n + 1))
        value = fill(n, charts, top, top)
        active = []
        for sign, _, a in faces(top):
            for args in ((a, top), (top, a)):
                result = compare(n, charts, *args)
                if result[-1] != "0":
                    active.append([*args, result])
        rows.append({"charts": charts, "top": str(value), "active": active})
    return rows
