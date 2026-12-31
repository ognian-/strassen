"""Exact collisions below the eventual field ceiling and a four-branch decoder."""

import argparse
import json
from itertools import combinations, product
from math import gcd
from pathlib import Path

from .calibrationsembeddings import collisions, mul, operator, types, values
from .calibrationsparity import LEGENDS, atom


def line(u):
    g = gcd(*u)
    if u[0] < 0 or u[0] == 0 and u[1] < 0:
        g *= -1
    return (u[0] // g, u[1] // g)


def powers():
    lookup = {}
    for tau in [0, 1]:
        for step, t in [(-1, (-1, 1)), (1, (0, 1))]:
            w = (-1, 2) if tau else (1, 0)
            for k in range(13):
                lookup[line(w)] = (tau, k * step)
                w = mul(w, t)
    return lookup


def geometry():
    p = operator()
    F = {w: values(w) for w in set(p.values())}
    rules = [
        ((1 << i) | (1 << j), (1 << k) | (1 << l), F[w])
        for (i, j, k, l), w in p.items()
        if any(w)
    ]
    lookup = powers()
    out = []
    for x in range(1, 128):
        i = (x & -x).bit_length() - 1
        L = [(b, v) for a, b, v in rules if a & x == a]
        for y in range(1, 128):
            k = (y & -y).bit_length() - 1
            D = F[p[i, i, k, k]]
            M = (1 << 120) - 1
            for b, v in L:
                if b & y == b:
                    M &= collisions(D, v)
            (r, mode), cl = types(D, M)
            if not mode:
                continue
            active = 10 + 4 * bool(x & 96) + bool(y & 96)
            groups = [
                [j for j in range(16) if j & active == j and cl[j] == s]
                for s in sorted(set(cl))
            ]
            assert len(groups) == r and all(groups)
            matches = []
            for s in range(1, active):
                if s & active != s or cl[s] != cl[s ^ active]:
                    continue
                target = lookup.get(line(D[s]))
                tied = cl[s] == cl[0] and D[s][0] % 5 == D[s][1] % 5 == 0
                if target or tied:
                    matches.append((s, D[s], target, tied))
            if 1 < r < 7:
                assert any(len(g) == 1 for g in groups)
                assert any(
                    s in (1, 2, 4, 8) and (tied or v and v[0] == 0)
                    for s, d, v, tied in matches
                )
            if r == 14:
                assert len(matches) == 2
            out.append((x, y, r, active, groups, matches, D))
    return out


TWO = [
    (-1, (1, -1), (1, 0), (2, 5), (1, 2)),
    (5, (1, 1), (1, 2), (3, 2), (1, 1)),
    (-1, (3, 2), (2, 5), (1, 0), (3, 1)),
    (5, (1, 0), (0, 1), (4, -1), (1, 0)),
]


def evaluate(p, r):
    # h=1, mu(1)=2*r and mu(t)=r.
    M = [[1 + 2 * r, p + r], [p + r, 1 + p - 2 * r]]
    return [
        sum(
            x * y * z
            for x, v in zip(LEGENDS[i + j], M, strict=True)
            for y, z in zip(LEGENDS[k + l], v, strict=True)
        )
        for i, j, k, l in product(range(2), repeat=4)
    ]


def bits(row):
    return sum((x & 1) << j for j, x in enumerate(row))


def tangent():
    F = list(product(LEGENDS[:3], repeat=4))
    A = [bits(atom(u)) for u in F]
    # Replace each factor by a coordinate unit, one at a time.
    U = [
        [bits(atom([*x[:i], r, *x[i + 1 :]])) for i in range(4) for r in LEGENDS[:2]]
        for x in F
    ]
    pairs = {}
    for i, j in combinations(range(len(A)), 2):
        pairs.setdefault(A[i] ^ A[j], []).append((i, j))
    directions = [
        bits(evaluate(p, r)) ^ bits(evaluate(0, 0)) for p, r in ((1, 0), (0, 1))
    ]

    def lifts(ids, W):
        e = [v - sum(A[i] >> k & 1 for i in ids) for k, v in enumerate(W)]
        assert all(t % 2 == 0 for t in e)
        z = bits([i // 2 for i in e])
        B = []
        for v in directions + [v for i in ids for v in U[i]]:
            for t in B:
                v = min(v, v ^ t)
            if v:
                B.append(v)
        for t in B:
            z = min(z, z ^ t)
        return not z

    out = []
    for p, r in product(range(2), repeat=2):
        W = evaluate(p, r)
        C = [
            lifts((i, j, k, l), W)
            for i, j in combinations(range(len(A)), 2)
            for k, l in pairs.get(bits(W) ^ A[i] ^ A[j], [])
            if j < k
        ]
        out.append((p, r, len(C), sum(C)))
    return out


def run():
    weights = [z[0] for z in TWO]
    columns = zip(*(atom(z[1:]) for z in TWO), strict=True)
    assert [
        sum(a * b for a, b in zip(weights, v, strict=True)) for v in columns
    ] == evaluate(8, -3)
    return {"masks": geometry(), "two": TWO, "mod4": tangent()}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
