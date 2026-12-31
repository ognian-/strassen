"""Full five-slot movement tariff. Lower bounds from transposed histories."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product

import numpy as np

from .horizons_polygon import panels


def gains(mark):
    """All layout gains on 600 unordered pairs differing by one transposition."""
    Z = panels(6, mark)
    P = list(permutations(range(5)))
    ix = {v: i for i, v in enumerate(P)}
    swaps = []
    for i, j in combinations(range(5), 2):
        for r, v in enumerate(P):
            w = list(v)
            w[i], w[j] = w[j], w[i]
            if ix[tuple(w)] > r:
                swaps.append((r, ix[tuple(w)]))
    a, b = np.array(swaps).T
    G = {}
    for p in P:
        d = {0: np.zeros(len(a), int)}
        q = [ix[tuple(v[i] for i in p)] for v in P]
        for k in range(1, 15):
            z = Z[0, k][q]
            d[k] = (z[a] != z[b]) * (
                1 + np.minimum.reduce([d[k ^ 1 << i] for i in range(4) if k >> i & 1])
            )
        G[p] = [
            (
                m,
                m.bit_count(),
                tuple(
                    int.from_bytes(np.packbits(d[m] >= j, bitorder="little"), "little")
                    for j in (1, 2, 3)
                ),
            )
            for m in d
            if m
        ]
    return G


def solver(G, moves, limit, size=3):
    layouts = [tuple(range(5))]
    for j in moves:
        v = layouts[-1]
        layouts.append((*v[:j], v[j + 1], v[j], *v[j + 2 :]))
    bank = {}
    for r, p in enumerate(layouts):
        for m, c, t in G[p]:
            if c <= size and t[0]:
                bank[t] = min(bank.get(t, (99, 0, 0)), (c, r, m))
    entries = sorted((c, r, m, a, b, d) for (a, b, d), (c, r, m) in bank.items())
    # original demands of 600 pairs are ordered by fewest available purchases
    support = [
        sum((a >> j & 1) << i for i, (_, _, _, a, b, d) in enumerate(entries))
        for j in range(600)
    ]
    order = sorted(set(support), key=int.bit_count)
    reprs = {v: sum(1 << j for j, s in enumerate(support) if s == v) for v in order}

    @lru_cache(None)
    def go(x, y, z, k):
        if not (x | y | z):
            return ()
        if k < 1 or (k < 2 and y) or (k < 3 and x):
            return
        need = x or y or z
        unit = 3 if x else 2 if y else 1
        H = next(v for v in order if reprs[v] & need)
        pivot = (reprs[H] & need) & -(reprs[H] & need)
        while H:
            q = H & -H
            H ^= q
            c, r, m, a, b, d = entries[q.bit_length() - 1]
            if c > k:
                break
            if (k - c < unit - 1 and not (b & pivot)) or (
                k - c < unit - 2 and not (d & pivot)
            ):
                continue
            R = go(
                x & ~a,
                (y & ~a) | (x & a & ~b),
                (z & ~a) | (y & a & ~b) | (x & b & ~d),
                k - c,
            )
            if R is not None:
                return ((r, m), *R)

    out = go((1 << 600) - 1, 0, 0, limit), go.cache_info().currsize
    go.cache_clear()
    return out


def types(d):
    # Terminal neighbors have identical full laws. Keep each visited ordered
    # triple only once. Normalize by every possible choice of first layout.
    def canonical(R):
        return min(
            tuple(sorted(tuple(q.index(t) for t in s) for s in R))
            for v in R
            for q in (
                v + tuple(sorted(set(range(5)) - set(v))),
                v + tuple(sorted(set(range(5)) - set(v), reverse=True)),
            )
        )

    bank = {}
    for m in range(1, d + 1):
        for w in product(range(4), repeat=m):
            if 2 not in w:
                continue
            p = list(range(5))
            R = {tuple(p[:3])}
            for i in w:
                p[i], p[i + 1] = p[i + 1], p[i]
                R.add(tuple(p[:3]))
            bank.setdefault(canonical(R), w)
    for Q in sorted(bank, key=len, reverse=True):
        if Q not in bank:
            continue
        for i in range(2, len(Q)):
            for R in combinations(Q, i):
                bank.pop(canonical(R), None)
    return list(bank.values())


def cuts():
    vertices = range(5)
    T = list(combinations(vertices, 2))
    F = {
        m: tuple((m >> i ^ m >> j) & 1 for i, j in T)
        for m in range(1, 32)
        if m.bit_count() <= 2
    }
    C = Counter()
    seeds = {}
    for n in (6, 7, 8):
        pairs = [m for m in F if m.bit_count() == 2]
        for r in combinations_with_replacement(F if n == 6 else pairs, n):
            D = tuple(map(sum, zip(*(F[t] for t in r), strict=True)))
            if min(D) < 3:
                continue
            singleton = [m for m in r if m.bit_count() == 1]
            if n == 6:
                assert len(set(r)) == 6
                assert len(singleton) <= 1
                assert all(
                    any(x and y == 3 for x, y in zip(F[m], D, strict=True)) for m in r
                )
                assert not singleton or all(
                    not singleton[0] & t for t in r if t.bit_count() == 2
                )
                C[tuple(sorted(D)), len(singleton)] += 1
            if singleton:
                continue
            sig = sum(
                1 << T.index(tuple(i for i in vertices if m >> i & 1)) for m in set(r)
            )
            seeds.setdefault(sig, (n, r))
    # A submask decides the cheapest available date-four list.
    available = {s: (v[0], s) for s, v in seeds.items()}
    for x in range(1, 1024):
        for k in range(10):
            y = x ^ (1 << k)
            if y < x and y in available:
                available[x] = min(available.get(x, (9, 0)), available[y])

    def mask(H):
        return 1 << T.index(tuple(sorted(H[-2:])))

    home = tuple(vertices)
    queue = [(home, mask(home), ())]
    best = 9
    seen = {(home, mask(home))}
    winners = []
    for h, m, w in queue:
        if m in available and available[m][0] < best:
            best = available[m][0]
            winners.append([best, len(w), w, seeds[available[m][1]][1]])
            if best <= 6:
                break
        for i in range(4):
            t = (*h[:i], h[i + 1], h[i], *h[i + 2 :])
            k = m | mask(t)
            if (t, k) not in seen:
                queue.append((t, k, (*w, i)))
                seen.add((t, k))
    return {
        "codes": [[*q, v] for q, v in sorted(C.items())],
        "seen": len(seen),
        "winners": winners,
    }


def run():
    data = cuts()
    for mark in (0, 1):
        H = panels(6, mark)
        sizes = [len(set(H[0, m])) for m in (1, 2, 4, 5, 6)]
        assert sizes[2] == 10 and max(sizes) < 30
        G = gains(mark)
        trials = []
        for j in (4, 5):
            limit = 8 if j == 4 and not mark else 7
            cases = []
            for w in types(j):
                solution, states = solver(G, w, limit)
                assert solution is None
                cases.append([w, states])
            trials.append([j, limit, cases])
        data[str(mark)] = {"sizes": sizes, "reject": trials}
    return data
