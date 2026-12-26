"""Quadratic critical events and strictly one-sided slope purchases."""

from functools import cache
from itertools import combinations

from gmpy2 import gcd
from gmpy2 import mpq as Q
from gmpy2 import mpz as Z

from ._drift import DEN, EARLY, H0, LATE, W0, J, L, R, jobs, mul

DIR = {8: -1, 9: 1, 10: -1, 12: -1}
BASE = Q(2402, 4979)
EPS = Q(1, DEN)
CAPS = (4979, 532468, 532469, 10**6, 10**7, 10**12, 10**30)


def minus(p, r):
    return tuple(a - b for a, b in zip(p, r, strict=True))


def submul(a, b, c, d):
    return minus(mul(a, b), mul(c, d))


def primitive(t):
    g = Z(0)
    for x in t:
        assert isinstance(x, (int, Z))
        g = gcd(g, x)
    assert g > 0
    return tuple(x // g for x in t)


def critical(early, late, f=EPS):
    """Early tie in q, then late comparison affine in q per height degree."""
    H = f.denominator
    F = f.numerator

    def load(job, S):
        return [
            (x * H, y * H, z * (H + (F * DIR[i] if i in S else 0)))
            for i, (x, y, z) in enumerate(jobs()[job])
        ]

    V = load(EARLY[0], early)
    a = V[10][0] - V[9][0]
    b, c = minus(V[9][1:], V[10][1:])
    assert a > 0 and b + R * c > 0 and b + L * c > 0

    def v(i, fixed=False):
        x, y, z = V[i]
        return x * b + a * y, x * c + (0 if fixed else a * z)

    B = submul(tuple(-x for x in v(9)), v(9, True), v(8), v(1, True))
    W = load(LATE[0], late)

    def terms(q):
        def row(i, fixed=False):
            x, y, z = W[i]
            return x, y + (0 if fixed else q * z)

        return submul(row(12), row(9, True), row(8), row(1, True))

    H0row = terms(0)
    return primitive(B), primitive(H0row + minus(terms(1), H0row))


@cache
def pair(S):
    return critical(S, S)


def active(A):
    return tuple(i for i in A if i in DIR)


@cache
def groups():
    d = {}
    for v in combinations(range(22), 2):
        d.setdefault(active(v), []).append(v)
    return d


def val(f, x):
    return f[0] + x * (f[1] + x * f[2])


def at(w, q):
    a, b = q.numerator, q.denominator
    return tuple(b * x + a * y for x, y in zip(w[:3], w[3:], strict=True))


def root(f, l, r, steps=176):
    assert val(f, l) < 0 < val(f, r)
    for _ in range(steps):
        t = (l + r) / 2
        if val(f, t) < 0:
            l = t
        else:
            r = t
    return l, r


def report(qs, k=36):
    l, r = qs
    a = int(l * 10**k)
    b = -int((-r * 10**k).__floor__())
    assert b - a in (0, 1)
    return [a, b]


def price(w, q):
    return root(at(w, q), W0, J)


def strict_left(E, N):
    def right(x, y):
        if x <= L * y:
            return False
        return x >= R * y or (E[0] * y + E[1] * x) * y + E[2] * x * x >= 0

    a, b, c, d = 0, 1, 1, 1
    while b + d <= N:
        top = right(a + c, b + d)
        x, y, v, w = (c, d, a, b) if top else (a, b, c, d)
        l, r = 1, 1 + (N - y) // w
        while r - l > 1:
            m = (l + r) // 2
            if right(x + m * v, y + m * w) == top:
                l = m
            else:
                r = m
        if top:
            c, d = c + l * a, d + l * b
        else:
            a, b = a + l * c, b + l * d
    assert (
        b * c - a * d == 1
        and max(b, d) <= N < b + d
        and not right(a, b)
        and right(c, d)
    )
    return Q(a, b), Q(c, d)


def event(E, W):
    a, b = root(E, L, R)
    assert val(E, BASE) < 0 and val(at(W, BASE), H0) < 0
    assert val(at(W, L), W0) < 0 and val(at(W, R), J) > 0
    assert 2 * E[2] * L + E[1] > 0 and 2 * E[2] * R + E[1] > 0
    return report((a, b)), report((price(W, a)[0], price(W, b)[1]))


def finite(E, W, n):
    l, r = strict_left(E, n)
    assert l >= BASE and val(E, l) < 0 and val(at(W, l), H0) < 0
    return [str(l), str(r), report(price(W, l))]
