"""One compulsory survivor changes the fourth mandatory floor."""

from collections import defaultdict
from functools import cache
from itertools import combinations, product

from gmpy2 import mpq as Q

from ..fiftyfour._takeover import bank, decimal, dot, primitive, vertices
from ..fiftyfour._takeover import order as raw_order
from ..fiftyfour.gainchoice import at
from ..fiftyfour.gainchoice import curve as raw_curve
from ..fiftythree.foxfaces import formula
from ..fortyseven.common import past

order = cache(raw_order)
curve = cache(raw_curve)


def hull(S):
    U = sorted(S, key=lambda u: (Q(u[1], u[0]), Q(u[2], u[0])))

    def half(ordering):
        R = []
        for w in ordering:
            while len(R) >= 2:
                u, v = R[-2:]
                area = sum(
                    u[k]
                    * (
                        v[(k + 1) % 3] * w[(k + 2) % 3]
                        - v[(k + 2) % 3] * w[(k + 1) % 3]
                    )
                    for k in range(3)
                )
                if area > 0:
                    break
                R.pop()
            R.append(w)
        return R[:-1]

    return half(U) + half(reversed(U))


def section(S, F):
    """Split at a signed kink, keeping any new rational boundary vertex."""
    d = [dot(F, w) for w in S]
    if min(d) >= 0 or max(d) <= 0:
        return [S]
    x, y = [], []
    for j, w in enumerate(S):
        if d[j - 1] * d[j] < 0:
            t = primitive(
                tuple(
                    abs(d[j - 1]) * u + abs(d[j]) * v
                    for u, v in zip(w, S[j - 1], strict=True)
                )
            )
            x.append(t)
            y.append(t)
        if d[j] >= 0:
            x.append(w)
        if d[j] <= 0:
            y.append(w)
    return [x, y]


@cache
def polygons():
    K, A, _B = bank()
    faces = defaultdict(set)
    for u in vertices(4):
        p = order(u, 4)
        assert all(abs(dot(f, u)) < p for i, f in enumerate(A) if i != 1)
        V = [(dot(f, u), i) for i, f in enumerate(K)]
        low = {(1 if n > 0 else -1) * (i + 1) for n, i in V if abs(n) > p}
        ties = {(1 if n > 0 else -1) * (i + 1) for n, i in V if abs(n) == p}
        for v in ties:
            for G in combinations(ties - {v}, 3 - len(low)):
                faces[v, tuple(sorted(low | set(G)))].add(u)
    out = [hull(U) for U in faces.values() if len(U) >= 3]
    out = [S for S in out if len(S) > 2]
    area = 0
    for S in out:
        for i, u in enumerate(S):
            w = S[i - 1]
            area += Q(w[1] * u[2] - w[2] * u[1], u[0] * w[0])
    assert area == 2
    return out


@cache
def mesh(a):
    F = bank()[1][a]
    cells = [
        R for P in polygons() for Q0 in section(P, F) for R in section(Q0, (0, 1, -1))
    ]
    V = sorted({u for S in cells for u in S})
    ids = {u: i for i, u in enumerate(V)}
    E = sorted(
        {tuple(sorted((ids[u], ids[S[j - 1]]))) for S in cells for j, u in enumerate(S)}
    )
    return V, E


@cache
def coords(u, a):
    K, A, _B = bank()
    den = order(u, 4)
    return Q(dot(A[a], u), den), Q(-K[8][0] * (u[1] - u[2]), den)


@cache
def profile(V, a, side, t):
    return [abs(z) + t * max(0, d * side) for z, d in [coords(u, a) for u in V]]


def G(u, a, s, t):
    K, A, _ = bank()
    return abs(dot(A[a], u)) - K[8][0] * t * max(0, (u[1] - u[2]) * s)


@cache
def score(k, b, s, t):
    V = vertices(k)
    W = [Q(G(u, b, s, t), order(u, k)) for u in V]
    return max(W), V[W.index(max(W))]


def scale(a, b, s, r, t):
    V, _E = mesh(a)
    A = profile(tuple(V), a, s, t)
    B = profile(tuple(V), b, r, t)
    M = max(B)
    assert M == score(4, b, r, t)[0]
    hits = [j for j, y in enumerate(B) if y == M]
    threshold = min(A[j] for j in hits)
    assert all(order(V[j], 3) > order(V[j], 4) for j in hits)
    return A, B, M, threshold, hits


def first(a, b, A, B, M, h, hits):
    """Local loss per unit decrease of inverse gain, with ties."""
    V, E = mesh(a)
    roots = {j for j in hits if A[j] == h}
    slopes = {(j, j): M / h for j in sorted(roots)}
    for i, j in E:
        if j in roots:
            i, j = j, i
        if i not in roots or A[j] >= h:
            continue
        # Use the affine piece active on *departure*. An absolute
        # value can change branch before the far endpoint.
        z, w = coords(V[i], b)[0], coords(V[j], b)[0]
        end = B[j] - (2 * abs(w) if z * w < 0 else 0)
        slopes[i, j] = (M - end) / (h - A[j])
    m = min(slopes.values())
    assert 0 < m <= M / h
    return m, sorted(k for k, v in slopes.items() if v == m)


def clipped(a, b, s, r, t, g, A, B):
    V, E = mesh(a)
    m, u = score(3, b, r, t)
    key = (-1, -1)
    for j, w in enumerate(V):
        if B[j] > m * max(1, g * A[j]):
            m, u, key = B[j] / max(1, g * A[j]), w, (j, j)
    for i, j in E:
        if max(B[i], B[j]) <= m:
            continue
        low = g * A[i] - 1
        high = g * A[j] - 1
        if low * high >= 0:
            continue
        w, v = V[i], V[j]
        # w/P(w) and v/P(v) both have fourth floor one.
        z = abs(high) * order(v, 4)
        y = abs(low) * order(w, 4)
        x, y = z.numerator * y.denominator, y.numerator * z.denominator
        p = primitive(tuple(x * e + y * f for e, f in zip(w, v, strict=True)))
        assert g * G(p, a, s, t) == order(p, 4)
        val = Q(G(p, b, r, t), order(p, 4))
        if val > m:
            m, u, key = val, p, (i, j)
    assert Q(G(u, b, r, t), min(order(u, 3), max(order(u, 4), g * G(u, a, s, t)))) == m
    return m, u, key


def ledger():
    bans = past(53, "fox")["bans"]
    groups = defaultdict(list)
    for ban, j, n, core, _, plan in bans:
        k, F, _h, N = formula(set(ban))
        assert k == j and n == N and sorted(F) == core and F <= set(plan)
        M = next(q["higher"] for q in past_faces() if q["level"] == j)
        L = tuple(sorted(set(M) - set(ban)))
        assert len(L) == 2 and set(L) <= F
        groups[j, L].append((ban, plan, n))
    assert sum(map(len, groups.values())) == 667
    assert sum(n for W in groups.values() for _, _, n in W) == 2588383
    return groups


@cache
def past_faces():
    return past(53, "foxfaces")["active"]


def test_loss(plan, a, b, s, r, t, ga, gb, u, m):
    K, A, B = bank()
    old = next(S for S in B if not S & 2)
    losses = sorted(set(plan) - {a, b}, key=lambda i: (i != 1, i))[:2]
    U = (set(plan) - set(losses)) | {i for i in range(len(A)) if old >> i & 1}
    vals = [abs(dot(f, u)) for f in K] + [
        ga * G(u, a, s, t)
        if i == a
        else gb * G(u, b, r, t)
        if i == b
        else abs(dot(A[i], u))
        for i in U
    ]
    V = sorted(vals, reverse=True)
    assert V[0] == gb * G(u, b, r, t) and V[4] * gb * m == V[0]
    return losses


def run(times, inputs):
    levels = past(53, "fox")["levels"]
    groups = ledger()
    rows = []
    samples = []
    summary = []
    local = []
    for a, b in [
        (23, 35),
        (35, 23),
        *[
            (a, b)
            for a, b in product((15, 23, 26, 35), repeat=2)
            if a != b and {a, b} != {23, 35}
        ],
    ]:
        tariffs = [
            (j, Q(levels[j][0]), L)
            for (j, pair), L in groups.items()
            if {a, b} == set(pair)
        ]
        for s, r in product((1, -1), repeat=2):
            c = curve(b, 4, "plus" if r == 1 else "minus")
            for t in sorted({Q(0), Q(100), *[t for t, *_ in c]}):
                A, B, M, h, hits = scale(a, b, s, r, t)
                assert M == at(c, t)[0]
                ma = score(4, a, s, t)[0]
                vis = 1 / score(1, a, s, t)[0]
                if not h:
                    rows.append([a, b, s, r, decimal(t), hits, None])
                    continue
                onset = 1 / h
                slope, directions = first(a, b, A, B, M, h, hits)
                if t == 0 and (s, r) == (1, 1):
                    for e in (8, 16, 32, 64, 128, 256):
                        z = h * (1 - Q(1, 2**e))
                        actual, _, _ = clipped(a, b, s, r, t, 1 / z, A, B)
                        if actual == M - slope * (h - z):
                            local.append([a, b, e, directions, decimal(slope * h / M)])
                            break
                    else:
                        raise AssertionError("Local contact not yet reached")
                ga = max(Q(1), onset * 2)
                m, u, key = clipped(a, b, s, r, t, ga, A, B)
                assert m < M
                rows.append(
                    [
                        a,
                        b,
                        s,
                        r,
                        decimal(t),
                        hits,
                        decimal(onset),
                        decimal(vis),
                        decimal(m / M),
                        key,
                        directions,
                        decimal(slope * h / M),
                    ]
                )
                if t not in (0, 100) or t == 0 and (s, r) != (1, 1):
                    continue
                for j, p, L in tariffs:
                    gb = (1 + max(1 / p, ga * ma)) / m
                    assert gb >= 1 and ga >= 1 and 1 / (gb * m) < min(p, 1 / (ga * ma))
                    loss = test_loss(L[0][1], a, b, s, r, t, ga, gb, u, m)
                    samples.append(
                        [
                            a,
                            b,
                            j,
                            s,
                            r,
                            int(t),
                            len(L),
                            decimal(ga),
                            decimal(gb),
                            decimal(1 / (gb * m)),
                            decimal(1 / (gb * M)),
                            loss,
                        ]
                    )
                    if t == 0:
                        summary.append(
                            [
                                a,
                                b,
                                j,
                                len(L),
                                int(onset < 1 / (p * ma)),
                                int(onset < vis),
                            ]
                        )
    return {
        "cells": len(polygons()),
        "grids": [[a, *map(len, mesh(a))] for a in (15, 23, 26, 35)],
        "events": rows,
        "first": local,
        "controls": samples,
        "order": summary,
    }
