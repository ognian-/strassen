"""Exact interval ordering of power and logarithmic moments for small positive lists."""

from collections import Counter
from itertools import combinations_with_replacement
from math import comb

PREC = 160
N = 1 << PREC
BASE = tuple(range(1, 13))
SENSORS = tuple((0, k) for k in range(2, 13)) + tuple(
    (j, k) for j in range(1, 7) for k in range(j + 1)
)


def lists(n):
    return list(combinations_with_replacement(BASE, n))


def bounds(x, r=512):
    # log(x)=2 atanh((x-1)/(x+1)), enclosing each term and the geometric tail.
    a, b = x - 1, x + 1
    u, v = 2 * N * a, b
    lo = 0
    for t in range(r):
        lo += u // ((2 * t + 1) * v)
        u *= a * a
        v *= b * b
    rem = u * b * b // ((2 * r + 1) * v * (b * b - a * a)) + 1
    return lo, lo + r + rem


def moment(x, j, k):
    if not j:
        return (N * min(k, x),) * 2
    if not k:
        return (N * x**j,) * 2
    if x == 1:
        return (0, 0)
    a, b = bounds(x)
    return (x**j * a**k // N ** (k - 1), x**j * b**k // N ** (k - 1) + 1)


def formal(x, k):
    # Identities on the twelve specified labels only. The empty
    # word denotes log(1)=0. This test never assumes independence.
    a, b = [
        (None, None),
        (None, None),
        (2, None),
        (3, None),
        (2, 2),
        (5, None),
        (2, 3),
        (7, None),
        (2, 2),
        (3, 3),
        (2, 5),
        (11, None),
        (2, 3),
    ][x]
    p, q = (3, 0) if x == 8 else (2, 1) if x == 12 else (1, 1)
    if a is None:
        return {}
    if b is None:
        return {(a,) * k: 1}
    if a == b:
        return {(a,) * k: (3 if x == 8 else 2) ** k}
    return {
        (a,) * i + (b,) * (k - i): comb(k, i) * p**i * q ** (k - i)
        for i in range(k + 1)
    }


def exact(xs, j, k):
    if not j:
        return sum(min(x, k) for x in xs)
    if not k:
        return sum(x**j for x in xs)
    c = Counter()
    for x in xs:
        for t, v in formal(x, k).items():
            c[t] += x**j * v
    return c


def readings(rows, j, k):
    A = [(0, 0)] + [moment(x, j, k) for x in BASE]

    def entry(v):
        return sum(A[x][0] for x in v), sum(A[x][1] for x in v)

    v = sorted((*entry(xs), i) for i, xs in enumerate(rows))
    codes = [-1] * len(rows)
    previous = -1
    rank = -1
    least = None
    test = None
    for a, b, i in v:
        if a > previous:
            if rank >= 0:
                least = min(least, a - previous) if least is not None else a - previous
            rank += 1
            base = i
            test = None
        else:
            if test is None:
                test = exact(rows[base], j, k)
            assert test == exact(rows[i], j, k)
        codes[i] = rank
        previous = max(b, previous)
    assert least is None or least > 0
    return codes, [rank + 1, None if least is None else least.bit_length() - 1 - PREC]


def bits(m):
    while m:
        yield (m & -m).bit_length() - 1
        m &= m - 1


def lean(s):
    out = []
    for x in sorted(set(s), key=lambda m: (m.bit_count(), m)):
        if not any(x & y == y for y in out):
            out.append(x)
    return out
