"""Minimum read counts for priced three-weight clocks. Erasure locations disclosed."""

import functools
import operator
from itertools import combinations
from math import gcd, lcm, prod

from . import frobenius as f

SHORT = {
    3: [1, 2, 4, 5, 7],
    6: [1, 5, 7, 11, 13],
    9: [1, 4, 7, 10],
    12: [1, 5, 7, 13],
    15: [1, 2, 4, 7],
    18: [1, 7, 13, 19],
    30: [1, 7, 11, 13],
    36: [1, 5, 7, 13],
    60: [1, 7, 11, 13],
}


def bezout(a, b):
    s, t, x, y = 1, 0, 0, 1
    while b:
        q, r = divmod(a, b)
        a, b = b, r
        s, x = x, s - q * x
        t, y = y, t - q * y
    return a, s, t


def inverse(nodes):
    # Rows (1,x,x^2). Combine all full minors instead of choosing one.
    assert sorted(set(nodes)) == nodes and len(nodes) >= 3
    d2 = gcd(*(y - x for x, y in combinations(nodes, 2)))
    d3 = 0
    M = [[0] * len(nodes) for _ in range(3)]
    for T in combinations(range(len(nodes)), 3):
        v = prod(nodes[j] - nodes[i] for i, j in combinations(T, 2))
        g, s, t = bezout(d3, v)
        assert s * d3 + t * v == g
        d3 = g
        M = [[s * a for a in row] for row in M]
        for j in T:
            u, w = [nodes[i] for i in T if i != j]
            b = (nodes[j] - u) * (nodes[j] - w)
            assert v % (b * d2) == 0
            c = t * (v // (b * d2))
            M[0][j] += c * u * w
            M[1][j] -= c * (u + w)
            M[2][j] += c
    assert d3 % d2 == 0
    m = d3 // d2
    for i, r in enumerate(M):
        assert [
            sum(a * x**j for a, x in zip(r, nodes, strict=True)) for j in range(3)
        ] == [m * int(i == j) for j in range(3)]
    return m, M


def gamma(g, L, parts):
    return lcm(*(d for d in f.divisors(L) if parts[d].get(g, 0)))


def proof_lower(g, L):
    h = L // g
    W = 2**g
    Q = 2**L
    if h % 3:
        # Find a modulus coprime to the entire class budget on which W has order 3.
        fix = L // gamma(g, L, f.cycles(L))
        a = W * W + W + 1
        b = fix * f.cheapest(Q, 3, 1)
        while gcd(a, b) > 1:
            a //= gcd(a, b)
        assert a > 1 and pow(W, 3, a) == 1 and W % a != 1
        return 6, ["three residues", a]
    if h in (3, 6):
        assert gamma(g, L, f.cycles(L)) == L
        # The odd part of each pairwise difference must divide the odd budget.
        # Gaps above 3h already exceed it, so this also excludes late schedules.
        D = (Q - 1) * (Q**2 - 1)
        assert W ** (3 * h) - 1 > D
        gaps = [i for i in range(1, 3 * h) if D % (W**i - 1) == 0]
        assert gaps == f.divisors(2 * h)
        possible = 0
        for a in range(1, h + 1):
            if gcd(a, h) != 1:
                continue
            for b, c, d in combinations(gaps, 3):
                if all(gcd(a + i, h) == 1 for i in (b, c, d)) and all(
                    j - i in gaps for i, j in combinations((b, c, d), 2)
                ):
                    possible += 1
        assert possible == 0
        return 5, ["allowed gaps", gaps]
    return 4, ["dimension plus one"]


def clock(L):
    Q = 1 << L
    M = L * f.cheapest(Q, 3, 1)
    parts = f.cycles(L)
    layers = list(parts)
    tests = {}
    common = 1
    cert = []
    for g in layers:
        h = L // g
        u = SHORT[h] if h % 3 == 0 else [1 + j * h for j in range(6)]
        t = [g * j for j in u]
        assert all(gcd(r, L) == g and 1 <= r <= 6 * L for r in t)
        bound, why = proof_lower(g, L)
        assert len(t) == bound
        tests[g] = {}
        for erased in (0, *t):
            y = [r for r in t if r != erased]
            a, R = inverse([1 << r for r in y])
            tests[g][erased] = (a, R, y)
        c = lcm(*(v[0] for v in tests[g].values()))
        charge = gamma(g, L, parts)
        assert M % (charge * c) == 0
        common = lcm(common, charge * c)
        cert.append([g, h, t, c, charge, why])
    assert common == M
    schedule = sorted(functools.reduce(operator.iadd, (row[2] for row in cert), []))
    assert len(set(schedule)) == len(schedule)
    data = {t: [(3 * t + 5 * i**2) % 11 - 4 for i in range(3)] for t in layers}
    values = {t: f.trace(L, 2, parts, data, t) for t in schedule}
    for erased in (0, *schedule):
        B = {}
        for g in layers:
            a, R, y = tests[g].get(erased, tests[g][0])
            assert erased not in y
            B[g] = [
                (M // a) * sum(c * values[r] for c, r in zip(v, y, strict=True))
                for v in R
            ]
        reg = {}
        for t in layers:
            for g in parts[t]:
                a = tests[g].get(erased, tests[g][0])[0]
                assert M % (a * t) == 0
            reg[t] = [
                sum(c * B[g][j] for g, c in parts[t].items()) // t for j in range(3)
            ]
        assert all(
            sum(reg[b][j] for b in layers if b % t == 0) == M * data[t][j]
            for t in layers
            for j in range(3)
        )
    assert max(schedule) == 6 * L
    return {
        "rational": 4 * len(layers),
        "minimum": len(schedule),
        "full": 6 * len(layers),
        "scalar": M,
        "last": max(schedule),
        "checks": len(schedule) + 1,
        "groups": cert,
    }


def run():
    return {str(L): clock(L) for L in (36, 60, 70)}
