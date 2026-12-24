"""Verify the missing incoming path. Compare marked and unmarked cyclic moments."""

from collections import Counter
from functools import cache

from ..campaign51_pilot import crossings, descent, path
from .common import past


def preimage(y, t, j):
    @cache
    def least(y, t, j):
        if j < 0 or j > t:
            return None
        if not j:
            return y << t
        if y % 3 == 0:
            return None
        a = least(2 * y, t - 1, j)
        if y % 3 != 2:
            return a
        b = least((2 * y - 1) // 3, t - 1, j - 1)
        return min((z for z in (a, b) if z), default=None)

    return least(y, t, j), least.cache_info().currsize


def controls():
    counts = Counter()
    for n in range(1, 10):
        labels = {}
        for x in range(1, 1025):
            trace = list(path(x, n))
            found = labels.setdefault(trace[-1], x) < x
            try:
                _, hits = crossings(trace)
            except ValueError:
                counts["outside"] += 1
                continue
            yes = False
            for i, l, e, h in hits:
                z, j = trace[i]
                y = (z - e) // 3**l
                v, N = preimage(y, i, j - l)
                counts["peak"] = max(counts["peak"], N)
                if v and v < x:
                    assert list(path(v, n))[-1] == trace[-1]
                    yes = True
            assert yes == found
            counts["true" if yes else "local" if hits else "negative"] += 1
    assert preimage(3, 5, 1)[0] is None
    return counts


def lifts():
    rows = []
    for _, k, *_ in past(49, "collatz"):
        for x in (2 * k + 1, 2 * (k + 2187 * 82) + 1):
            L = descent(x)[2]
            M = []
            for h in range(1, 17):
                n = 0
                while n < len(L) and sum(L[: n + 1]) < h:
                    n += 1
                for a in (1, 3, 11):
                    y = x + (2187 * a << h)
                    U = descent(y)[2]
                    j = next(
                        (i for i, (l, r) in enumerate(zip(L, U)) if l != r),
                        min(len(L), len(U)),
                    )
                    assert j == min(n, len(U))
                M.append(n)
            rows.append([x, L, M])
    return rows


@cache
def representatives(q, k):
    import numpy as np

    v = np.arange(q**k)
    return np.minimum.reduce(
        [v // (q**i) + v % (q**i) * q ** (k - i) for i in range(k)]
    )


def compare(S, q, m):
    import numpy as np

    primes = (2, 3, 5, 7, 19)
    M = 2 * 3 * 5 * 7 * 19

    def expand(w):
        a = [np.zeros(q**i, dtype=np.int64) for i in range(m + 1)]
        a[0][0] = 1
        for j, c in enumerate(w):
            for i in range(min(m, j + 1), 0, -1):
                a[i][c::q] += a[i - 1]
            if j % 16 == 15:
                for t in a:
                    t %= M
        return a

    A, B = map(expand, S)
    out = {}
    for i in range(1, m + 1):
        diff = (A[i] - B[i]) % M
        cyc = np.zeros_like(diff)
        np.add.at(cyc, representatives(q, i), diff)
        for p in primes:
            z = out.setdefault(p, [None, None])
            for j, u in enumerate([diff, cyc]):
                pos = np.flatnonzero(u % p)
                if len(pos) and z[j] is None:
                    k = int(pos[0])
                    z[j] = [i, k, int(u[k] % p)]
    return out


def patterns():
    a, b = "110", "101"
    C = a * 2 + b * 9 + a * 2 + b * 21
    D = a * 2 + b * 21
    X, Y = C + D, D + C
    out = []
    for d in range(5):
        sides = []
        for middle in (X, Y):
            bits = b + a * 4 + b * 21 + middle
            sides.append(
                [
                    2
                    if bits.startswith(b + a * 4 + b, i)
                    else int(bits.startswith("010", i))
                    for i in range(len(bits) - 19)
                ]
            )
        assert all(w.count(2) == 1 for w in sides)
        A = compare(sides, 3, 8)
        B = [compare([[int(x == j) for x in w] for w in sides], 2, 11) for j in (1, 0)]
        assert A[5][0][0] == d + 2 and A[5][1][0] == d + 3
        out.append([d, A, B])
        X, Y = X + Y, Y + X
    return out


def run(times, inputs):
    return {"controls": controls(), "lifts": lifts(), "probes": patterns()}
