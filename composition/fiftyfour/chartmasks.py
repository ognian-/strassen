"""Exact seven answer masks on all 2^36 normalized four-row addresses."""

from collections import Counter
from itertools import combinations, product
from math import prod

import numpy as np

from ..fiftythree._frames import basis, direct
from ..fiftythree.pencils import combine, units


def frame(v):
    return [v >> (4 * i) & 15 for i in range(4)]


def square(v):
    u = frame(v)
    return sum(combine(u, x) << (4 * i) for i, x in enumerate(u))


def zero_chart():
    # The vector 15 lies in the kernel.
    for a, b, c in product(range(16), repeat=3):
        yield (a ^ b ^ c) << 12 | c << 8 | b << 4 | a


def power_mask(U):
    z = 0
    for v in range(1, 8):
        x = combine(U, v)
        z |= (x == square(x)) << (v - 1)
    return z


def physical(U):
    # Convert the differences from the identity to a slice presentation.
    return [
        sum(
            (int(tok) >> (4 * i) & 15) << (4 * j)
            for j, tok in enumerate((0x8421, *(v ^ 0x8421 for v in U)))
        )
        for i in range(4)
    ]


def gl(n):
    return prod((1 << n) - (1 << i) for i in range(n))


def direct_sum(n, count):
    # Simultaneous binary eigenspaces. Require the fixed vector to lie in label zero.
    total = 0
    for labels in combinations(range(n + count - 1), count - 1):
        stops = (-1, *labels, n + count - 1)
        sizes = [stops[i + 1] - stops[i] - 1 for i in range(count)]
        total += gl(n) // prod(gl(t) for t in sizes) * ((1 << sizes[0]) - 1)
    return total // ((1 << n) - 1)


def contents():
    allm = list(zero_chart())
    E = np.array([v for v in allm if v == square(v)], dtype=np.uint16)
    assert len(E) == direct_sum(4, 2) == 177
    valid = np.zeros(65536, dtype=np.uint8)
    valid[E] = 1
    H = E[:, None] ^ E[None, :]
    line = int(valid[H].sum())
    assert line == direct_sum(4, 4)
    T = Counter()
    for e in E:
        # The three basis directions are required to pass.
        code = (
            valid[H]
            + 2 * valid[e ^ E[:, None]]
            + 4 * valid[e ^ E[None, :]]
            + 8 * valid[e ^ H]
        )
        T.update(
            {i: int(c) for i, c in enumerate(np.bincount(code.ravel(), minlength=16))}
        )
    assert sum(T.values()) == len(E) ** 3
    return len(E), line, T


def count(mask, one, two, three):
    L = units(mask)
    V = []
    for v in L:
        if v not in basis(V):
            V.append(v)
    if len(V) < 3:
        if len(L) == 3:
            return two * 4096
        return one ** len(V) * 4096 ** (3 - len(V))
    z = sum((combine(V, c) in L) << i for i, c in enumerate((3, 5, 6, 7)))
    return sum(t for k, t in three.items() if z & k == z)


def subsets(N):
    H = list(N)
    for i in range(7):
        for j in range(128):
            if not j >> i & 1:
                H[j] -= H[j | (1 << i)]
    assert min(H) >= 0
    assert all(
        v == sum(c for k, c in enumerate(H) if k & j == j) for j, v in enumerate(N)
    )
    return H


def missed(x, y):
    # Maps on the quotient basis 1,2,4,15. P fixes 1 and Q sends 2 to 3.
    P = 0x1001
    Q = 0x3030
    return [((P if x >> i & 1 else 0) ^ (Q if y >> i & 1 else 0)) for i in range(3)]


def run(times, inputs):
    a, b, c = contents()
    N = [count(v, a, b, c) for v in range(128)]
    H = subsets(N)
    assert N[0] == 1 << 36 and N[127] == direct_sum(4, 8)
    assert all(N[w] == N[127] for w in range(128) if w.bit_count() >= 6)
    short = {}
    for x, y in combinations(range(1, 8), 2):
        U = missed(x, y)
        missing = 127 ^ power_mask(U)
        assert missing.bit_count() == 2 and not direct(basis(physical(U)))
        short[missing] = U
    assert len(short) == 21
    by_size = [
        sorted(Counter(N[w] for w in range(128) if w.bit_count() == k).items())
        for k in range(8)
    ]
    return {
        "one": a,
        "line": b,
        "spanning": sorted(c.items()),
        "allPass": N,
        "exact": H,
        "bySize": by_size,
        "blockers": sorted(short.items()),
    }
