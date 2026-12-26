"""Exact projective vertices for two order statistics of the mandatory bank."""

from functools import cache
from itertools import combinations, pairwise, product

from gmpy2 import mpq as Q
from gmpy2 import mpz as Z

from ..fiftythree._fox import bank, dot, primitive, tops
from ..fiftythree._levels import cross, cuts, sub


def box():
    return [(Z(1), Z(x), Z(y)) for x, y in [(0, 0), (1, 0), (1, 1), (0, 1)]]


def raw(K):
    P = box()
    yield from P
    for a, b in combinations(K, 2):
        for h in (sub(a, b), tuple(x + y for x, y in zip(a, b, strict=True))):
            for u, v in zip(P, P[1:] + P[:1], strict=True):
                x, y = dot(h, u), dot(h, v)
                if x * y < 0:
                    yield tuple(
                        abs(y) * s + abs(x) * t for s, t in zip(u, v, strict=True)
                    )
    for u, _ in cuts(K):
        yield u


def order(u, k):
    K = bank()[0]
    return sorted((abs(dot(g, u)) for g in K), reverse=True)[k - 1]


@cache
def vertices(k):
    K, _, _ = bank()
    # Four disjoint independent triples give four positive readings
    # at every (1,x,y), even off the square.
    assert all(
        dot(a, cross(b, c))
        for a, b, c in zip(K[:12:3], K[1:12:3], K[2:12:3], strict=True)
    )
    seen = set()
    for u in raw(K):
        w, x, y = u
        if w <= 0 or not (0 <= x <= w and 0 <= y <= w):
            continue
        v = primitive(u)
        p = order(v, k)
        n = sum(abs(dot(a, v)) == p for a in K)
        # Keep all possible changes of the active affine row, including
        # spurious vertices from coincident cuts.
        if n + (x in (0, w)) + (y in (0, w)) >= 3:
            seen.add(v)
    if k == 1:
        assert all(primitive(u) in seen for *_, P in tops() for u in P)
    return sorted(seen, key=lambda u: (Q(u[1], u[0]), Q(u[2], u[0])))


def coefficient(f, u, k):
    p = order(u, k)
    scale = -bank()[0][8][0]
    return Q(scale * max(Z(0), u[1] - u[2]), p), Q(abs(dot(f, u)), p)


def upper(lines, base=0):
    # Returns (start of active ray, index) in order of increasing slope.
    hull = []
    for i, (m, b) in sorted(enumerate(lines), key=lambda j: (j[1][0], -j[1][1])):
        if hull and m == lines[hull[-1][1]][0]:
            continue
        while hull:
            t, j = hull[-1]
            a, c = lines[j]
            s = (c - b) / (m - a)
            if s <= t:
                hull.pop()
            else:
                break
        hull.append((s if hull else Q(base), i))
    return hull


def point(k, i):
    K, A, _ = bank()
    u = vertices(k)[i]
    p = order(u, k)
    active = [j - 18 for j, f in enumerate(K) if abs(dot(f, u)) == p]
    leading = [j - 18 for j, f in enumerate(K) if abs(dot(f, u)) > p]
    high = [j for j, f in enumerate(A) if abs(dot(f, u)) > p]
    same = [j for j, f in enumerate(A) if abs(dot(f, u)) == p]
    return {
        "id": i,
        "u": list(map(str, u)),
        "active": active,
        "above": leading,
        "extras": high,
        "equal": same,
    }


def score(f, u, t):
    return abs(dot(f, u)) + t * (-bank()[0][8][0]) * max(Z(0), u[1] - u[2])


def chord(i0, i1, t, mx, k, f):
    """Where can the support line touch the whole chord?

    Split at every signed comparison with any of the four affine
    expressions whose maximum is the amplified row. Check the original
    function on open pieces and at every exact crossing.
    """
    u, v = (vertices(k)[i] for i in [i0, i1])
    K, A, _ = bank()
    C = -K[8][0]
    cuts = {Q(0), Q(1)}
    for g, a, b in product(K + A, (-1, 1), (0, 1)):
        for s in (-1, 1):

            def dif(x, g=g, s=s, a=a, b=b):
                return mx * s * dot(g, x) - a * dot(f, x) - b * C * t * (x[1] - x[2])

            x, y = dif(u), dif(v)
            if x * y < 0:
                cuts.add(x / (x - y))

    def eval_at(r):
        w = tuple(
            (r.denominator - r.numerator) * a + r.numerator * b
            for a, b in zip(u, v, strict=True)
        )
        den = order(w, k)
        w0 = score(f, w, t)
        assert w0 <= mx * den
        if w0 < mx * den:
            return 0
        if k == 4:
            assert sum(abs(dot(z, w)) > den for z in K) == 3
            # At these segments no optional measurements can hide
            # the fourth reading, regardless of the survivor set.
            assert all(abs(dot(z, w)) < den for z in A)
        return 1

    cuts = sorted(cuts)
    mid = [(x + y) / 2 for x, y in pairwise(cuts)]
    values = [eval_at(x) for x in cuts[1:-1] + mid]
    assert len(set(values)) == 1
    return values[0], len(cuts)


def decimal(x):
    return int((10**18 * x.numerator) // x.denominator)


def transitions(k, j):
    f = bank()[1][j]
    V = vertices(k)
    L = [coefficient(f, u, k) for u in V]
    E = upper(L)
    events = []
    for idx, (t, i) in enumerate(E):
        m, b = L[i]
        value = t * m + b
        ties = [r for r, (a, d) in enumerate(L) if t * a + d == value]
        assert all(t * a + d <= value for a, d in L)
        if not idx:
            assert t == 0 and ties == [i]
        else:
            assert {E[idx - 1][1], i}.issubset(ties)
        # There is a unique vertex in every open parameter interval.
        assert [r for r, x in enumerate(L) if x == (m, b)] == [i]
        if len(ties) > 1:
            # At most a collinear set. Any maximizer belongs to its
            # convex hull in the original square by the cell argument.
            line = cross(V[ties[0]], V[ties[-1]])
            assert all(dot(line, V[a]) == 0 for a in ties)
        chords = [chord(a, d, t, value, k, f) for a, d in pairwise(ties)]
        events.append([i, decimal(t), decimal(1 / value), ties, chords])
    return events
