"""Sharp planar tests for signed Hasse residues with prescribed count rows."""

from bisect import bisect_left
from functools import cache
from itertools import combinations
from math import comb

ORDERS = (3, 9, 26, 89)
V = [tuple(comb(i, j) for j in ORDERS) + (1 - i % 2, i % 2) for i in range(225)]


@cache
def old(i):
    tests = []
    for j in (i, i - 2, i - 6):
        for h in (3, 2, 1):
            a = V[j][h].bit_length() - V[j][h - 1].bit_length()
            if a > 0:
                tests.append(
                    (h, a, sum(abs(v[h] - (v[h - 1] << a)) for v in V[1 : i + 1]))
                )
    return tests


def visit(m, t):
    H = [(V[m], "")]
    for i in range(m - 1, m - 1 - t, -1):
        A = V[i]
        signs = (A, tuple(-u for u in A), (0,) * 6)
        cand = [
            (tuple(x + y for x, y in zip(v, s, strict=True)), w + j)
            for v, w in H
            for s, j in zip(signs, "+-0", strict=True)
        ]
        a, b, c, d = [comb(i, j + 1) for j in ORDERS]
        cuts = old(i - 1)
        H = [
            (v, w)
            for v, w in cand
            if abs(v[3]) <= d
            and abs(v[2]) <= c
            and abs(v[1]) <= b
            and abs(v[0]) <= a
            and all(abs(v[j] - (v[j - 1] << k)) <= q for j, k, q in cuts)
        ]
    return H


def piece(points, count):
    d = len(points)
    base = [-sum(p[j] for p in points) for j in range(2)]
    if count is None:
        return (*base, [(2 * x, 2 * y) for x, y in points if x])
    take = d + count
    assert 0 <= take <= 2 * d
    doubled = [p for p in points for _ in range(2)]
    u = base[0] + sum(x for x, y in doubled[:take])
    v = base[1] + sum(y for x, y in doubled[:take])
    E = [(a - x, b - y) for (x, y), (a, b) in zip(doubled, doubled[take:]) if a != x]
    return (u, v, E)


def merge(A, B):
    x, y, a = A
    z, w, b = B
    x += z
    y += w
    xs = [x]
    ys = [y]
    i = j = 0
    while i < len(a) or j < len(b):
        if j == len(b) or (i < len(a) and a[i][1] * b[j][0] <= b[j][1] * a[i][0]):
            dx, dy = a[i]
            i += 1
        else:
            dx, dy = b[j]
            j += 1
        x += dx
        y += dy
        xs.append(x)
        ys.append(y)
    return xs, ys


@cache
def polygon(i, a, b, counts):
    def group(indices, n):
        return piece([(V[j][a], V[j][b]) for j in indices], n)

    if len(counts) == 2:
        return merge(
            group(range(2, i + 1, 2), counts[0]), group(range(1, i + 1, 2), counts[1])
        )
    return merge(group(range(1, i + 1), counts[0] if counts else None), (0, 0, []))


def lower(P, x, y):
    u, v = P
    j = bisect_left(u, x)
    if j == len(u) or x < u[0]:
        return False
    if u[j] == x:
        return y >= v[j]
    return (y - v[j - 1]) * (u[j] - u[j - 1]) >= (x - u[j - 1]) * (v[j] - v[j - 1])


def failures(i, r, s):
    counts = [(), (r[4] + r[5],), r[4:]][s]
    out = []
    for a, b in combinations(range(4), 2):
        hit = 0
        for sign in (-1, 1):
            P = polygon(i, a, b, tuple(sign * x for x in counts))
            if not lower(P, sign * r[a], sign * r[b]):
                hit = sign
        if hit:
            out.append([a, b, hit])
    return out


def study(m, t):
    H = visit(m, t)
    i = m - 1 - t
    tally = [0] * 4
    first = [None] * 3
    for v, w in H:
        tally[0] += 1
        for s in range(3):
            z = failures(i, v, s)
            if z:
                if first[s] is None:
                    first[s] = [w, v, z]
                break
            tally[s + 1] += 1
    polygon.cache_clear()
    return [m, t, tally, first]


def det(M):
    if not M:
        return 1
    return sum(
        (-1) ** i * v * det([row[:i] + row[i + 1 :] for row in M[1:]])
        for i, v in enumerate(M[0])
    )


def minors(joints):
    A = [list(V[j]) for j in joints]
    return [(-1) ** k * det([row[:k] + row[k + 1 :] for row in A]) for k in range(6)]


def six(i=208):
    joints = [31, 88, 89, 149, 201]
    h = minors(joints)
    assert h[3] > 0 and all(h)

    def score(v):
        return sum(x * y for x, y in zip(h, v, strict=True))

    Z = [score(v) for v in V[1 : i + 1]]
    assert all(not Z[j - 1] for j in joints)
    origin = [
        sum((x > 0) * y - (x < 0) * y for x, y in zip(Z, r, strict=True))
        for r in zip(*V[1 : i + 1], strict=True)
    ]
    y = origin.copy()
    y[3] += 1
    assert score(y) == sum(map(abs, Z)) + h[3]
    assert not failures(i, tuple(y), 2)
    lifts = []
    for k in range(6):
        A = [[V[j][s] for j in joints] for s in range(6) if s != k]
        target = [int(s == 3) for s in range(6) if s != k]
        den = det(A)
        nums = [
            det(
                [row[:r] + [t] + row[r + 1 :] for row, t in zip(A, target, strict=True)]
            )
            for r in range(5)
        ]
        assert den and max(map(abs, nums)) * 10**50 < abs(den)
        assert [sum(a * b for a, b in zip(row, nums, strict=True)) for row in A] == [
            den * t for t in target
        ]
        lifts.append([den, nums])
    return {"joints": joints, "h": h, "origin": origin, "lifts": lifts}


def ordered(i=208):
    x = [1 if 2 <= j < 26 or j > 128 else -1 for j in range(1, i + 1)]
    y = tuple(
        sum(a * b for a, b in zip(x, r, strict=True))
        for r in zip(*V[1 : i + 1], strict=True)
    )
    assert y[4:] == (0, 0)
    target = (*y[:4], 1, -1)
    assert not failures(i, target, 0) and not failures(i, target, 1)
    assert failures(i, target, 2) == [[2, 3, -1]]
    return target


def run(times, inputs):
    return {
        "six": six(),
        "shift": ordered(),
        "fronts": [study(m, 14) for m in range(220, 225)],
    }
