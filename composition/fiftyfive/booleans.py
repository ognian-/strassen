"""Partial decisions with arbitrary Boolean questions and one hostile ordinary reply."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import comb

from ..fiftyfour.pathprices import tariff


def cap(n, d):
    assert 0 <= d < n <= 7
    if d == 0:
        return 1
    if d == 1:
        return 2
    if d == 2:
        return n + 1
    if d == 3:
        return 2 * n
    if d == 4:
        return 1 + n + comb(n, 2)
    if d == 5:
        return (1 << (n - 1)) - (n == 7)
    return 1 << (n - 1)


def envelope(n):
    k = next(i for i in range(10) if 2**i >= n + i + 1)
    C = [
        [
            cap(n, (n * (n + k) - 1 - (n + k) * i - n * j) // (n + k))
            if i * (n + k) + n * j < n * (n + k)
            else 0
            for j in range(n + k)
        ]
        for i in range(n)
    ]
    if n == 2:
        # The extra parity branch forbids these two leaves.
        C[0][2] = 1
        C[1][2] = 0

    @cache
    def F(i, j):
        if i >= n or j >= n + k or not C[i][j]:
            return []
        q = C[i][j]
        L = [q - c for c in range(q + 1)]
        for dx, dy in [(1, 0), (0, 1)]:
            S = F(i + dx, j + dy)
            for a, u in enumerate(S):
                for b, v in enumerate(S):
                    if u < dy * b or v < dy * a:
                        continue
                    c = a + b
                    if c > len(L) - 1:
                        L.extend([-1] * (c - len(L) + 1))
                    L[c] = max(L[c], u + v - dy * c)
        return L

    out = [[F(i, j) for j in range(n + k)] for i in range(n)]
    F.cache_clear()
    return [n, k, C, out]


def centres(k, g):
    return [multiply(i, g) for i in range(1 << k)]


def multiply(x, g):
    z = 0
    while x:
        z ^= g * (x & -x)
        x &= x - 1
    return z


def encode(value):
    # Check columns are the five unit vectors. Use the other twelve columns
    # among the first seventeen for the twelve transmitted bits.
    data = [j for j in range(1, 18) if j & (j - 1)]
    word = 0
    idx = 0
    for i, j in enumerate(data):
        if value >> i & 1:
            word |= 1 << (j - 1)
            idx ^= j
    for b in range(5):
        if idx >> b & 1:
            word |= 1 << ((1 << b) - 1)
    return word


def decode(word):
    idx = 0
    for j in range(17):
        if word >> j & 1:
            idx ^= j + 1
    if idx:
        word ^= 1 << (idx - 1)
    data = [j for j in range(1, 18) if j & (j - 1)]
    return sum((word >> (j - 1) & 1) << i for i, j in enumerate(data))


def balls(n, k, r, g):
    V = centres(k, g)
    d = Counter(x.bit_count() for x in V)
    assert max(V) < 1 << n and d[0] == 1
    assert min(t for t in d if t) > 2 * r
    sizes = [comb(n, q) for q in range(r + 1)]
    assert sum(sizes) * len(V) == 1 << n
    cases = 0
    if k == 12:
        for i in range(len(V)):
            x = encode(i)
            assert decode(x) == i
            for b in range(17):
                assert decode(x ^ (1 << b)) == decode(x & ~(1 << b)) == i
            cases += 35
    else:
        allwords = [
            x ^ sum(1 << t for t in U)
            for x in V
            for j in range(r + 1)
            for U in combinations(range(n), j)
        ]
        assert sorted(allwords) == list(range(1 << n))
    return [n, k, r, g, sorted(d.items()), sizes, cases]


def run(times, inputs):
    levels = [envelope(n) for n in range(1, 7)]
    limits = [len(q[-1][0][0]) - 1 for q in levels]
    assert limits == [1, 2, 6, 14, 44, 94]
    protected = []
    for n in range(1, 8):
        for d in range(n):
            room = cap(n, d)
            assert (room >= 1 << (d + 1)) == (n == 7 and d == 2)
            protected.append([n, d, room, 1 << (d + 1)])
    tests = []
    for j in range(1, 85):
        u = Q(j, 84)
        for n, bill in ((7, Q(3)), (23, 17 * u + 3)):
            low = tariff(n, 12 * u, 6, 6, 0)[0] / Q(12)
            win = bill < low
            assert win == (u > Q(2, 7) if n == 7 else Q(1, 3) < u < Q(1, 2))
            if j in [24, 28, 30, 35, 42, 45]:
                tests.append([n, str(u), str(low), str(bill)])
    return {
        "upper": levels,
        "limits": limits,
        "protected": protected,
        "cover": [balls(7, 4, 1, 11), balls(23, 12, 3, 2787)],
        "tariffs": tests,
    }
