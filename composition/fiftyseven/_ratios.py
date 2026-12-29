"""Finite incidence questions on one vertex of the five-label board."""

from collections import defaultdict
from itertools import combinations, product


def menu(p, d):
    costs = {}
    for a, charge in enumerate([0, 1, 2, 2], 1):
        for s, power in product((1, -1), repeat=2):
            if a % p:
                costs.setdefault((s * pow(a, power, p)) % p, charge)
    assert sorted(costs) == list(range(1, p))
    return [
        (i, j, x, costs[x])
        for i, j in combinations(range(d), 2)
        for x in range(2, p - 1)
    ]


def words(p, d, Q, keep):
    live = [(a, b) for a, b in combinations(keep, 2)]
    tests = [
        (u, a, b, x) for u, (a, b, x, _) in enumerate(Q) if a in keep and b in keep
    ]
    blocks = defaultdict(list)
    for t in product(range(1, p), repeat=len(keep) - 1):
        V = [0] * d
        for i, x in zip(keep, (1, *t), strict=True):
            V[i] = x
        free = tuple((V[a] == V[b]) - (V[a] + V[b] == p) for a, b in live)
        hits = sum(1 << u for u, a, b, x in tests if V[a] * x % p == V[b])
        if not sum(V) % p:
            bit = 1
        else:
            bit = 0
        blocks[free].append((tuple(V), hits, bit))
    return blocks


def demands(p, d, installed=False):
    Q = menu(p, d)
    D = {}
    for r in range(3 if installed else d, d + 1):
        for ports in combinations(range(d), r):
            for K in words(p, d, Q, ports).values():
                for v, a, z in K:
                    if not z:
                        continue
                    for w, b, t in K:
                        if not t:
                            assert a != b
                            D.setdefault(a ^ b, (v, w))
    A = []
    for x in sorted(D, key=lambda x: (x.bit_count(), x)):
        if not any((y & x) == y for y in A):
            A.append(x)
    return Q, [D[x] for x in A], A, len(D)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit
