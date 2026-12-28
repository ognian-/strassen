"""Exact switch degrees on the binary grid and one extra labelled bit."""

import itertools
from functools import cache
from time import perf_counter

import numpy as np

from .gainlaw import phase, trace

# Schedules found by increasing the input precision and pruning on carry degree.
SPARSE = {
    5: [9, 1, 1, 1, 1],
    6: [1, 9, 1, 1, 1, 1],
    7: [17, 1, 9, 1, 1, 1, 1],
    8: [129, 17, 1, 9, 1, 1, 1, 1],
    9: [249, 129, 17, 1, 9, 1, 1, 1, 1],
    10: [609, 249, 129, 17, 1, 5, 1, 1, 1, 1],
    11: [1569, 609, 249, 129, 17, 47, 5, 1, 1, 1, 1],
    12: [3617, 1569, 609, 13, 129, 3, 7, 5, 1, 1, 1, 1],
    13: [3465, 3617, 1569, 609, 249, 129, 17, 1, 9, 1, 1, 1, 1],
    14: [14241, 3465, 49, 1569, 913, 317, 61, 109, 47, 9, 3, 1, 1, 1],
    15: [16177, 14241, 3465, 111, 333, 507, 13, 199, 111, 1, 5, 1, 1, 1, 1],
    16: [8193, 16177, 14241, 3465, 479, 469, 111, 195, 195, 17, 1, 9, 3, 1, 1, 1],
    17: [
        126233,
        8193,
        16177,
        14241,
        3465,
        3617,
        1569,
        609,
        249,
        129,
        17,
        1,
        9,
        3,
        1,
        1,
        1,
    ],
}


def values(w, cap=None):
    if cap is None:
        cap = len(w)
    mask = (1 << cap) - 1
    t = np.zeros(1 << len(w), dtype=np.int64)
    for i, b in enumerate(w):
        t[1 << i : 2 << i] = (t[: 1 << i] + (int(b) << i)) & mask
    return t


def anf(v):
    x = v.copy()
    h = 1
    while h < len(x):
        z = x.reshape(-1, 2 * h)
        z[:, h:] ^= z[:, :h]
        h *= 2
    return x


@cache
def weights(k):
    return np.array([i.bit_count() for i in range(1 << k)])


def degree(v):
    w = anf(v)
    return int(weights(len(v).bit_length() - 1)[w != 0].max(initial=0))


def ordinary(w):
    y = values(w)
    gray = y ^ (y >> 1)
    assert np.unique(y).size == len(y)
    d = [degree(v) for v in (y, np.argsort(y), gray, np.argsort(gray))]
    assert d[0:2] == d[2:]
    return d[:2]


def options(t, u):
    choices = {}
    for s in range(t):
        a = (u[s] << (t - s)) - u[t]
        choices[a % (1 << t)] = [s, t]
        choices[(-a) % (1 << t)] = [t, s]
    return choices


def find_schedule(k, target, sides=(0, 1)):
    """Finite search for complete marks with forward and/or inverse degree <= target.

    At precision h a state fixes the lower residues of all possible coefficient
    choices. Higher choices at position h can add only linear terms of x.
    """
    u = trace(1, 2, k)

    def score(w):
        return k if w == 1 else ((w - 1) & (1 - w)).bit_length() - 1

    choices = [
        [t << i for t in sorted(options(k - i, u), key=score, reverse=True)]
        for i in range(k)
    ]
    d = k - target
    if d < 1:
        return [w[0] >> i for i, w in enumerate(choices)]
    if target < 1 or any(
        not any((x - (1 << i)) % (1 << d) == 0 for x in row)
        for i, row in enumerate(choices)
    ):
        return None

    def visit(h, w):
        t = values([v >> i for i, v in enumerate(w)], h + 1)
        high = t >> h
        inverse = high[np.argsort(t % (1 << h))]
        if any(degree((high, inverse)[j]) > h + 1 - d for j in sides):
            return None
        children = [
            tuple(dict.fromkeys(x % (2 << h) for x in choices[i] if x % (1 << h) == s))
            for i, s in enumerate((*w, 0))
        ]
        if h == k - 1:
            return [row[0] >> i for i, row in enumerate(children)]
        for row in itertools.product(*children):
            child = visit(h + 1, row)
            if child is not None:
                return child
        return None

    return visit(d, tuple(1 << i for i in range(d)))


def minimum(k, u):
    # Lower bound from every tail and every ordering of its two marks.
    rows = [options(t, u) for t in range(k, 0, -1)]

    def obstruction(i, row):
        v = max((t - 1 & 1 - t).bit_length() - 1 if t != 1 else k for t in row)
        return k - i - v

    lower = max([1] + [obstruction(i, r) for i, r in enumerate(rows)])
    w = SPARSE.get(k, [1] * k)
    pairs = [r[t] for r, t in zip(rows, w, strict=True)]
    assert ordinary(w) == [lower, lower]
    return lower, pairs


def reducible(y, d):
    """Test every actual report by a degree-d inverse on k+1 binary variables."""
    n = len(y)
    k = n.bit_length() - 1
    a = np.argsort(y % n)
    assert np.array_equal(y[a] % n, np.arange(n))
    g = y[a] >> k
    wt = weights(k)
    high = wt > d

    def pack(v):
        return int.from_bytes(np.packbits(v[high], bitorder="little"), "little")

    echelon = {}

    def reduce_column(x):
        while x and x.bit_length() in echelon:
            x ^= echelon[x.bit_length()]
        return x

    # Lower monomials already supply every coefficient of degree <=d.
    for mask in np.flatnonzero(wt < d):
        values = g * ((np.arange(n) & mask) == mask)
        x = reduce_column(pack(anf(values)))
        if x:
            echelon[x.bit_length()] = x
    target = anf(a)
    for j in range(k):
        if reduce_column(pack((target >> j) & 1)):
            return False, len(echelon)
    return True, len(echelon)


def extra(w):
    k = len(w)
    y = values(w, k + 1)
    gray = y ^ (y >> 1)
    naive = degree(np.argsort(y % (1 << k)))
    costs = []
    for d in range(1, naive + 1):
        yes, r = reducible(y, d)
        costs.append(r)
        if yes:
            break
    assert yes
    out = degree(y)
    assert degree(gray) == out
    return [out, naive, len(costs), costs]


def gaptest(w):
    # For even length the top term can be missing exactly one low position.
    hits = []
    for b in range(1, len(w) - 1):
        q = int(np.bitwise_xor.reduce(values(w[:b], b + 2)))
        if q >> (b + 1):
            hits.append(b)
    return hits


def residue_test(depth):
    # For k>=b+2 use the unit root to compute all coefficient weights needed at b.
    limit = 1 << (depth + 2)
    root = (1 - phase(1, 2, depth + 2) * 2) % limit
    assert (root * root - root + 4) % limit == 0 and root % 4 == 1
    L = (2 - root) * pow(root, -1, limit) % limit
    survivors = [0]
    terms = np.zeros(1, dtype=np.uint64)
    counts = []
    for b in range(1, depth + 1):
        terms = np.concatenate((terms, terms + (pow(root, 1 - b, limit) << (b - 1))))
        q = 1 << (b + 2)
        assert pow(root, 1 << b, q) == 1
        if b > 1:
            survivors += [x + (1 << (b - 1)) for x in survivors]
        lost = []
        for k in survivors:
            scale = pow(root, k, q) * (L % q) % q
            if int(np.bitwise_xor.reduce(terms * scale)) & (1 << (b + 1)) == 0:
                lost.append(k)
        counts.append(len(lost))
        survivors = lost
    return {"bits": depth, "survivors": sorted(survivors), "counts": counts}


def cube(w, S):
    k = len(w)
    y = values(w)
    ids = [
        sum(1 << j for i, j in enumerate(S) if t >> i & 1) for t in range(1 << len(S))
    ]
    x = y[ids] >> (k - 1)
    assert x.sum() % 2
    return [S, "".join(str(int(v)) for v in x)]


def run(times, inputs):
    result = {}
    stamp = perf_counter()
    u = trace(1, 2, 32)
    raw = [2 * a - b for a, b in itertools.pairwise(u)]
    for k in range(1, 18):
        w = raw[:k][::-1]
        q = 1 << k
        z = [x * pow(w[0], -1, q) % q for x in w]
        data = {
            "consecutive": ordinary(w),
            "normalized": ordinary(z),
            "best": minimum(k, u),
        }
        assert data["normalized"] == [max(1, k - 3)] * 2
        if 5 <= k <= 17:
            hits = gaptest(w)
            assert data["consecutive"] == [k - 3 + int(bool(hits))] * 2
            data["omissions"] = hits
        if k <= 12:
            data["parity"] = extra(w)
            data["changed"] = extra(raw[1 : k + 1][::-1])
        if k == 7:
            data["quartic"] = [cube(w, [0, 2, 3, 4]), cube(z, [1, 2, 3, 4])]
        result[k] = data
    times["grids"] = perf_counter() - stamp
    stamp = perf_counter()
    result["residues"] = residue_test(20)
    assert all(gaptest(raw[:k][::-1]) for k in (18, 20))
    times["residues"] = perf_counter() - stamp
    return result
