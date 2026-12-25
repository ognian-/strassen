"""Equal marked columns. Half sizes, one singleton and two crossing triples."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations as cmb
from itertools import combinations_with_replacement
from math import isqrt

from .marksix import profile


def dot(x, y):
    return (x & y).bit_count() % 2


Y = tuple(i for i in range(1, 16) if i != 8)


def P(x, b, c):
    # bridge negative weight t at b, -t at c or pure pair with t at b, 1-t at c
    return tuple((dot(x, y), dot(b, y) - dot(c, y)) for y in Y)


def R(y, t):
    return y[0] + y[1] * t


def match(p, t, indices=tuple(range(14))):
    def good(i, j):
        if t is None:
            return p[i] == p[j] == (0, 0) or p[i] != p[j] and (0, 0) not in (p[i], p[j])
        a, b = R(p[i], t), R(p[j], t)
        return bool(a and b and a != b or not (a or b))

    E = {i: {j for j in indices if j > i and good(i, j)} for i in indices}

    def rec(S, T):
        if not S:
            yield T
            return
        i = min(S)
        for j in E[i] & S:
            yield from rec(S - {i, j}, (*T, (i, j)))

    return list(rec(set(indices), ()))


@cache
def roots(a, b, c):
    if not (a or b or c):
        return None
    if c == 0:
        return (-Q(a, b),) if a and b else ()
    d = b * b - 4 * a * c
    if d < 0 or (w := isqrt(d)) ** 2 != d:
        return ()
    return tuple(t for x in (-w, w) if (t := Q(-b + x, 2 * c)))


@cache
def coeff(p, q, x, y):
    (a, b), (c, d) = p, q
    (i, j), (k, l) = x, y
    return a * k - c * i, b * k - d * i, a * l - c * j, b * l - d * j


@cache
def cross(x, y):
    a, b, c, d = x
    e, f, g, h = y
    return roots(a * g - e * c, a * h + b * g - e * d - f * c, b * h - f * d)


@cache
def combine(S, u, t):
    E = []
    R0 = set()
    R1 = set()
    for p, q in S:
        if p == q:
            if not p[1]:
                if p[0]:
                    return False
            else:
                R0.add(-Q(p[0], p[1]))
        elif (0, 0) in (p, q):
            h = p if p[0] or p[1] else q
            if not h[1]:
                return False
            R0.add(-Q(*h))
        else:
            for a, b in (p, q, (p[0] - q[0], p[1] - q[1])):
                if b and p[0] * q[1] != q[0] * p[1]:
                    R1.add(-Q(a, b))
    if len(R0) > 1 or R0 & R1 or 0 in R0:
        return False
    E = [e for e in u if any(e)]
    L = None
    if t is not None:
        L = [Q(t)]
    elif E:
        for m in E:
            if (L := cross(E[0], m)) is not None:
                break
    if L is None:
        return True
    for a in L:
        V = set(R0)
        for p, q, r, s in E:
            if r + s * a:
                V.add(-(p + q * a) / (r + s * a))
            elif p + q * a:
                break
        else:
            if len(V) <= 1 and not (R1 & V) and 0 not in V:
                return True
    return False


def pairtest(J, A, B, t):
    return combine(
        tuple(sorted({(B[i], B[j]) for i, j in J})),
        tuple(sorted({coeff(A[i], A[j], B[i], B[j]) for i, j in J})),
        t,
    )


def profiles():
    sizes = [(a, b) for a in range(1, 4) for b in range(9) if b != 1]
    feasible = []
    for d, scalars, exceptions in profile(6):
        if d == 8:
            continue
        exc = [(0, 0)] if d == 6 else [(a, exceptions[0] - a) for a in range(2, 5)]
        for a, b in exc:
            if d == 7 and (b < 0 or b == 1 or a + (int(b > 0) if b <= 3 else b) < 5):
                continue
            for L in combinations_with_replacement(
                [p for p in sizes if sum(p) in scalars], len(scalars)
            ):
                if sorted(map(sum, L)) != scalars:
                    continue
                if sum(t[0] for t in L) + a > 8 or sum(t[1] for t in L) + b > 8:
                    continue
                x, y, z = (L.count(p) for p in ((1, 0), (2, 0), (1, 2)))
                if x:
                    assert y >= 2 or z >= 2 or (y and z)
                else:
                    assert y == 2 and z >= 2
                feasible.append([L, (a, b)])
    return feasible


def run(times, inputs):
    panel = []
    for x, b, c in [(2, 1, 2), (1, 8, 9), (1, 8, 10)]:
        A = P(x, b, c)
        cand = [
            P(z, a, d)
            for z in range(1, 8)
            if z not in (x, b, c)
            for a, d in cmb([a for a in range(8, 16) if a not in (b, c)], 2)
        ]
        for t in (None,) if b < 8 else (None, 1):
            M = match(A, t)
            assert all(not pairtest(J, A, B, t) for J in M for B in cand)
            panel.append([[x, b, c], t, len(M), len(cand)])
    return {"profiles": profiles(), "anchors": panel}
