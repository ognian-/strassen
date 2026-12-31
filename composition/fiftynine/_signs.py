"""Signs are edge differences of a cyclic word on 24 vertices."""

from collections import Counter
from functools import cache
from itertools import product
from math import gcd

from ._installed import twice

W = [
    1,
    11,
    18,
    20,
    25,
    7,
    22,
    16,
    5,
    27,
    14,
    12,
    0,
    19,
    10,
    24,
    21,
    15,
    26,
    8,
    13,
    23,
    6,
    4,
]
S = [-1, -1, 1, 1, 1, -1, 1, 1, 1, 1, 1, -1, 1, -1, -1, 1, -1, 1, -1, 1, -1, -1, 1, 1]
N = len(W)
FULL = 2**N - 1


def bits(x):
    while x:
        t = x & -x
        yield t.bit_length() - 1
        x ^= t


def positions():
    return [[i for i, j in enumerate(W) if j % 4 == c] for c in range(4)]


@cache
def rows():
    return [[t[49 + j] for j in W] for t in twice()]


def edge(x):
    return [1 if (x >> i ^ x >> ((i + 1) % N)) & 1 == 0 else -1 for i in range(N)]


def loss(x):
    return gcd(
        FULL,
        *(
            sum(v * (1 << j) * (-1 if (x >> j) & 1 else 1) for j, v in enumerate(r))
            for r in rows()
        ),
    )


def colors():
    lists = []
    for group in positions():
        r = []
        for signs in product([1, -1], repeat=len(group)):
            y = [
                sum((1 << j) * t[j] * s for j, s in zip(group, signs, strict=True))
                for t in rows()
            ]
            z = gcd(FULL, *y)
            r.append(
                (sum(1 << j for j, s in zip(group, signs, strict=True) if s < 0), z)
            )
        lists.append(r)
    return lists


@cache
def profiles():
    tables = colors()
    hist = Counter({FULL: 1})
    rare = {0: FULL}
    local = []
    for q in tables:
        rates = Counter(v for x, v in q)
        local.append(sorted(rates.items()))
        c = Counter()
        for a, b in hist.items():
            for i, j in rates.items():
                c[gcd(a, i)] += b * j
        hist = c
        rare = {
            a | b: gcd(i, j)
            for a, i in rare.items()
            for b, j in q
            if not b & 1 and gcd(i, j) > 1
        }
    assert all(v % 2 == 0 for v in hist.values())
    totals = sorted((g, r // 2) for g, r in hist.items())
    assert len(rare) == sum(r for g, r in totals if g != 1)
    assert all(v == loss(x) for x, v in rare.items())
    return local, totals, rare


def label(x):
    if x & 1:
        x ^= FULL
    return profiles()[2].get(x, 1)
