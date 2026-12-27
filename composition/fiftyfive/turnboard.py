"""One radius-twelve board. Independent lists and a single moving path."""

import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from ..fiftyfour._ringgraph import bits, edges, mask
from ..liv_pilot.shells import index, point

N = 625


def board():
    jump = [
        (x, y) for x, y in product(range(-4, 5), repeat=2) if max(abs(x), abs(y)) == 4
    ]
    T = []
    for j in range(N):
        a, b = point(j + 1)
        T.append(tuple(q for x, y in jump if j < (q := index(a + x, b + y) - 1) < N))
    G = edges(N, map(mask, T))
    return T, G


def certificates():
    return json.loads(Path(__file__).with_name("_turnboard.json").read_text())


def weight(G, data):
    sites = data["joint_sites"]
    assert len(set(sites)) == len(sites)
    nz = len(sites)
    M = [[0] * nz for _ in sites]
    val = iter(data["joint_upper"])
    for i, a in enumerate(sites):
        assert 0 <= a < N and G[a]
        for j in range(i, nz):
            t = next(val)
            assert type(t) is int
            if i != j and t:
                assert G[a] >> sites[j] & 1
            M[i][j] = M[j][i] = t
    assert next(val, None) is None
    return M


def verify(M):
    # A downward approximation in the positive semidefinite order.
    pivots = []
    for i in range(len(M)):
        p = M[i][i]
        assert p > 0
        pivots.append(p)
        for j in range(i + 1, len(M)):
            q = M[i][j]
            for k in range(j, len(M)):
                M[j][k] -= (q * M[i][k]) // p
            M[j][j] -= len(M) - i
    return min(pivots)


def fractional(G, data):
    sites = data["joint_sites"]
    names = data["support_names"]
    assert len(names) == len(sites)
    assert min(names) >= 0 and max(names) == 37
    for i, j in combinations(range(len(sites)), 2):
        if names[i] == names[j]:
            assert not G[sites[i]] >> sites[j] & 1
    weights = data["dual"]
    assert len(weights) == len(sites)
    assert all(type(a) is int and a >= 0 for a in weights)
    assert sum(weights) == 189
    count = [0] * len(sites)
    for indices, w in data["cover"]:
        assert type(w) is int and w > 0
        assert len(indices) == len(set(indices))
        for i in indices:
            assert 0 <= i < len(sites)
            count[i] += w
        assert all(not G[sites[i]] >> sites[j] & 1 for i, j in combinations(indices, 2))
    assert min(count) == 5 and sum(w for _, w in data["cover"]) == 189
    weighted = {j: a for j, a in zip(sites, weights, strict=True) if a}
    maximum = independent(G, weighted)
    assert maximum == 5
    return {
        "scalar": 38,
        "multicover": [189, 5],
        "dual_sites": len(weighted),
        "sequential_reader": sequential(names, data["cover"], G, sites),
    }


def sequential(names, cover, G, sites):
    """Construct and independently decode every ordered pair of destinations."""
    five = [[] for _ in sites]
    label = 0
    for L, w in cover:
        for i in L:
            five[i].extend(range(label, label + w))
        label += w
    q = 1
    sizes = []
    while True:
        q = (189 * q + 4) // 5
        sizes.append(q)
        if (q - 1).bit_length() < (38 ** len(sizes) - 1).bit_length():
            break
    palettes = [
        [189 * k + c for k in range(7) for c in five[i][:5]]
        + [189 * 7 + 38 * k + a for k in range(3)]
        for i, a in enumerate(names)
    ]
    for i, a in enumerate(sites):
        assert len(set(palettes[i])) == 38
        for j in range(i):
            if G[a] >> sites[j] & 1:
                assert set(palettes[i]).isdisjoint(palettes[j])
    assert len({P[a] for P in palettes for a in names}) == sizes[1]
    return {"sizes": sizes[:5], "first_bit": [len(sizes), q, (q - 1).bit_length()]}


def independent(G, weights):
    def go(m):
        best = 0
        while m:
            i = next(bits(m))
            m ^= 1 << i
            best = max(best, weights[i] + go(m & ~G[i]))
        return best

    return go(mask(weights))


def joint(G, data):
    M = weight(G, data)
    rate = Fraction(sum(map(sum, M)), sum(row[i] for i, row in enumerate(M)))
    assert rate > Fraction(370148, 10000)
    support = sum(bool(x) for row in M for x in row)
    low, threshold = 0, 4096
    while low + 1 < threshold:
        mid = (low + threshold) // 2
        if (rate / 37) ** mid >= 2:
            threshold = mid
        else:
            low = mid
    assert (rate / 37) ** low < 2 <= (rate / 37) ** threshold
    return {
        "sites": len(M),
        "entries": support,
        "min_pivot": verify(M),
        "ratio": str(rate),
        "double": threshold,
    }


def ends(G, W):
    # The surviving nonconflict components must be isolated vertices or bicliques.
    left = mask(i for i in range(N) if G[i] and W[i])
    groups = []
    while left:
        i = next(bits(left))
        b = left & ~(G[i] | 1 << i)
        if b:
            j = next(bits(b))
            a = left & ~(G[j] | 1 << j)
        else:
            a = 1 << i
        assert i in bits(a) and not a & b
        for t, u in ((a, b), (b, a)):
            assert all((left & ~(G[v] | 1 << v)) == u for v in bits(t))
        groups.append([[list(bits(c)), sum(W[j] for j in bits(c))] for c in (a, b)])
        left ^= a | b
    return groups, sum(max(x, y) for (_, x), (_, y) in groups)


def paths(T, G, data):
    A = data["one"]
    B = [int(w, 16) for w in data["two_hex"]]
    assert len(A) == len(B) == N
    assert min(A) == 0 and max(A) == 41
    assert all(B[i].bit_count() == (len(T[i]) if G[i] else 0) for i in range(N))
    for L in T:
        assert len({A[i] for i in L}) == len(L)
        assert all(not B[i] & B[j] for i, j in combinations(L, 2))
    names = max(v.bit_length() for v in B)
    assert names <= 714
    W = [1] * N
    rows = []
    tails = []
    for m in range(1, N + 1):
        next_w = [sum(W[i] for i in L) for L in T]
        if not any(next_w):
            break
        cap = [0] * 42
        for i, k in enumerate(A):
            if G[i]:
                cap[k] = max(cap[k], W[i])
        lo = max(next_w)
        if m == 1:
            lo = 38
        if str(m) in data["weighted_cliques"]:
            C = data["weighted_cliques"][str(m)]
            assert all(G[i] >> j & 1 for i, j in combinations(C, 2))
            lo = max(lo, sum(W[i] for i in C))
        hi = sum(cap)
        if m == 2:
            hi = min(hi, names)
        if m >= 135:
            terms, exact = ends(G, W)
            assert lo <= exact <= hi
            tails.append([m, terms])
            lo = hi = exact
        rows.append([m, next_w[0], max(next_w), lo, hi])
        W = next_w
    assert len(rows) == 138
    return {
        "two_names": names,
        "peak": max(rows, key=lambda x: x[2]),
        "rows": rows,
        "tail": tails,
    }


def run(times, inputs):
    begin = perf_counter()
    T, G = board()
    data = certificates()
    scalar = [
        sum(bool(row) for row in T),
        max(map(len, T)),
        sum(bool(g) for g in G),
        sum(g.bit_count() for g in G) // 2,
        len(set(data["one"])),
    ]
    times["board"] = perf_counter() - begin
    begin = perf_counter()
    certified = joint(G, data)
    certified.update(fractional(G, data))
    times["joint"] = perf_counter() - begin
    begin = perf_counter()
    moving = paths(T, G, data)
    times["moving"] = perf_counter() - begin
    return {"board": scalar, "joint": certified, "moving": moving}
