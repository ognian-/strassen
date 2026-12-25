"""Rank profiles and two-sided normalized pair obstructions."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import isqrt

edges = list(combinations(range(1, 16), 2))


def bits(p, q):
    return sum(
        ((x & y).bit_count() % 2) << j
        for j, (x, y) in enumerate(
            ((p[0], q[0]), (p[0], q[1]), (p[1], q[0]), (p[1], q[1]))
        )
    )


def combine(p):
    return sum(
        1 << j for j, q in enumerate(edges) if bits(p, q) in (0, 6, 9, 7, 11, 13, 14)
    )


allow = [combine(p) for p in edges]
mask = [(1 << a) | (1 << b) for a, b in edges]


@cache
def maxmatch(ok):
    if not ok:
        return 0
    e = (ok & -ok).bit_length() - 1
    v = ok ^ (1 << e)
    return max(
        maxmatch(v),
        1
        + maxmatch(sum(1 << i for i in range(len(edges)) if not mask[e] & mask[i]) & v),
    )


def rec(need, ok, p=(), used=0, st=0):
    if not need:
        yield p, ok
        return
    for i in range(st, len(edges)):
        if mask[i] & used:
            continue
        v = ok & allow[i]
        if maxmatch(v) >= 5:
            yield from rec(need - 1, v, p + (edges[i],), used | mask[i], i + 1)


avoid = [sum(1 << j for j, t in enumerate(edges) if i not in t) for i in range(16)]


def mat(k, v):
    if k == 0:
        yield ()
        return
    if not v or maxmatch(v) < k:
        return
    e = (v & -v).bit_length() - 1
    i, j = edges[e]
    yield from ((edges[e],) + t for t in mat(k - 1, v & avoid[i] & avoid[j]))
    yield from mat(k, v ^ (1 << e))


def mx(v):  # y=H(x)
    a, b, c, d = [v >> k & 1 for k in range(4)]
    return d - b, -d, a + d - b - c, c - d


def prod(T, U):
    a, b, c, d = T
    e, f, g, h = U
    return a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h


def roots(a, b, c):
    if not a:
        return [] if not b else [Q(-c, b)]
    d = b * b - 4 * a * c
    if d < 0 or isqrt(d) ** 2 != d:
        return []
    return sorted({Q(-b + h, 2 * a) for h in (isqrt(d), -isqrt(d))})


def validate(S):
    e = [[] for _ in range(10)]
    for i, row in enumerate(S):
        for j, v in enumerate(row):
            if v:
                M = mx(v)
                e[i].append((5 + j, M))
                a, b, c, d = M
                e[5 + j].append((i, (d, -b, -c, a)))
    visited = {}
    for x in range(10):
        if x in visited:
            continue
        visited[x] = (1, 0, 0, 1)
        q = [x]
        domain = None
        for i in q:
            for j, M in e[i]:
                T = prod(M, visited[i])
                if j not in visited:
                    visited[j] = T
                    q.append(j)
                    continue
                a, b, c, d = T
                u, v, w, z = visited[j]
                A = a * w - c * u
                B = a * z + b * w - c * v - d * u
                C = b * z - d * v
                if not (A or B or C):
                    continue
                if domain is None:
                    domain = roots(A, B, C)
                domain = [t for t in domain if A * t**2 + B * t + C == 0]
                if not domain:
                    return None
        if domain is None:
            continue
        for i in q:
            a, b, c, d = visited[i]
            domain = [
                t for t in domain if 0 != a * t + b != c * t + d and c * t + d != 0
            ]
            if not domain:
                return None
    return visited, domain


def table(side=7):
    T = []
    for d in range(1, side + 3):
        for p in range(1, d + 1):
            for q in range(1, d + 1):
                if p + q > d + 1 or d > p * q:
                    continue
                for r in range(min(p, q) + 1):
                    for n in range(d + (d > 1), 17):
                        T.append((d, n, p, q, r))

    def rec(a, J, c, b, e):
        if b < 0 or e < 0:
            return
        if b == 0:
            yield J
            return
        for i in range(a, len(T)):
            d, n, p, q, r = T[i]
            if d > b:
                break
            if n > e or d - r > c:
                continue
            yield from rec(i, J + [(d, n, p, q, r)], c - d + r, b - d, e - n)

    for D in range(side, side + 3):
        for P in rec(0, [], D - side, D, 16):
            X = list(zip(*P))
            act = sum(t[-1] == 1 and t[1] == 1 for t in P)
            if act > side - 6:
                continue
            n = sum(X[1])
            z = 16 - n
            rs = sum(X[4])
            ok = 1
            for k in (2, 3):
                for count in range(5):
                    for J in combinations(range(len(P)), count):
                        h = sum(P[j][k] for j in J)
                        if h > 4:
                            continue
                        end = sum(P[j][1] for j in J) + 4 - h + z
                        if end >= 11 or side == 8 and act < 2 and end >= 10:
                            ok = 0
                            break
                    if not ok:
                        break
            if ok:
                yield D, P, act, z, rs


def run(times, inputs):
    hist = Counter()
    partner = {}
    for n in (3, 5, 6):
        stat = Counter()
        for p, ok in rec(n - 1, allow[0], (edges[0],), mask[0], 1):
            stat[maxmatch(ok)] += 1
            if n == 5:
                for q in mat(5, ok):
                    T = tuple(tuple(bits(x, y) for y in q) for x in p)
                    hist["candidates"] += 1
                    assert validate(T) is None
        partner[n] = stat
    assert partner[3] == {5: 432} and not partner[6]
    records = []
    for d, p, a, z, s in table():
        if a != 1 or any(x[1] == 1 and x[-1] == 0 for x in p):
            continue
        pairs = sum(t[4] * int(t[0] + 1 == t[1]) for t in p)
        records.append([d, pairs, p])
    return {"graph": partner, "products": hist, "sizes": records}
