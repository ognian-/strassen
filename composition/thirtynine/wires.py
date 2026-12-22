"""Observed centres. Insufficient slots outside a plane and odd-direction test."""

from ..thirtyeight.wires import line, sub
from collections import Counter
from itertools import product, combinations
from math import gcd


def perp(vectors):
    if len(vectors) == 1:
        ((a, b),) = vectors
        return line((b, -a))
    (a, b, c), (x, y, z) = vectors
    return line((b * z - c * y, c * x - a * z, a * y - b * x))


def check(obs, mu):
    m = obs.count(mu)
    G = [sub(x, mu) for x in obs if x != mu]
    d = len(mu)
    points = sorted(set(G))
    # Every maximal flat of observations off zero has d affine generators.
    hyper = set()
    for P in combinations(points, d):
        v = perp([sub(x, P[0]) for x in P[1:]])
        if v:
            hyper.add(v)
    blocked = 0
    for v in hyper:
        counts = Counter(sum(a * b for a, b in zip(x, v)) for x in G)
        blocked = max(blocked, max(n for c, n in counts.items() if c))
    odd = [x for x, n in Counter(map(line, G)).items() if n % 2]
    rank = min(2, len(odd))
    if d == 3 and rank == 2:
        normal = perp(odd[:2])
        if any(sum(a * b for a, b in zip(x, normal)) for x in odd):
            rank = 3
    pairs = [
        [i, j] for i in range(8 - m, 9) for j in range(8 - m, 9) if i + j <= 16 - m
    ]
    if m == 1 and len(odd) > 1:
        pairs = [[7, 7]]
    if m == 1 and rank > 2 or blocked > 8:
        pairs = []
    return [
        mu,
        [i for i, x in enumerate(obs) if x == mu],
        blocked,
        len(odd),
        rank,
        pairs,
    ]


def run(times, inputs):
    # Under a linear change of address the only variable dependence is
    # the position outside a dependent triple.
    shapes = [(1, 2, 4, 8), (1, 2, 4, 7)] + [
        (1, 2, 3)[:i] + (4,) + (1, 2, 3)[i:] for i in range(4)
    ]
    values = [(a, b) for a in range(-3, 4) for b in range(1, 4) if a and gcd(a, b) == 1]
    result = []
    for A in shapes:
        obs = [tuple((-1) ** ((j & y).bit_count()) for j in A) for y in range(16)]
        cases = []
        for (a, b), (c, d) in product(values, repeat=2):
            cases.append(
                (
                    (a, b, c, d),
                    [(b * x + a * y, d * z + c * w) for x, y, z, w in obs],
                    False,
                )
            )
        for rel in product((-2, -1, 1, 2), repeat=4):
            if rel[-1] < 0 or gcd(*rel) > 1:
                continue
            cases.append(
                (
                    rel,
                    [
                        tuple(rel[-1] * t[i] - rel[i] * t[-1] for i in range(3))
                        for t in obs
                    ],
                    True,
                )
            )
        rows = []
        for params, obs2, circuit in cases:

            def rank2(z):
                return (
                    all(z)
                    if not circuit
                    else sum(bool(x) for x in z) >= 2 and line(z) != line(params[:3])
                )

            C = Counter(obs2)

            rows.append([int(circuit), params, [check(obs2, t) for t in C if rank2(t)]])
        result.append([A, rows])
    return result
