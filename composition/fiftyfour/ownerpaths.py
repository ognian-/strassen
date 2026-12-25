"""Minimum legal time to excuse owner 73, with and without a specified endpoint."""

import json
from collections import Counter
from itertools import permutations, product

from ..fiftythree.owners import dates, sources
from ._dates import Book, read


def play(B, path):
    Q = B.P[:]
    data = []
    for i, x in path:
        assert Q[i] != x
        Q[i] = x
        z = read(Q, B.H, B.initial)
        if z is None:
            return
        data.append([i, x, *z])
    if not data[-1][3]:
        return
    return data


def cover(B, q):
    # All previously unused address classes touching a required owner.
    return sorted(
        (t for t in B.unused if t & q), key=lambda t: (-(t & q).bit_count(), t)
    )


def replay(B, i, j, A):
    P = B.P
    H = B.H
    x = P[i]
    lost = B.initial & ~dates(P[:i] + P[i + 1 :], H)[0]
    assert not H[A] & lost
    h = 125 - j
    assert {h, j} == {60, 65}
    options = cover(B, lost)
    for r in range(1, 4):
        T = [orders for orders in permutations(options, r) if not lost & ~join(orders)]
        if T:
            break
    else:
        raise ValueError("uncovered")
    # Two positions can handle r=1,2. For r=3 use both apparently
    # redundant dates, then release one when the move finishes.
    best = {}

    def try_path(W):
        data = play(B, W)
        if data:
            price = max(t[2] for t in data)
            hist = next(n for n, (*_, z, k) in enumerate(data, 1) if z)
            key = (len(W), price, hist)
            best.setdefault(key, data)

    for T0 in T:
        t = [B.unused[u][0] for u in T0]
        if r == 1:
            try_path([(i, t[0]), (j, x), (i, A)])
        if r == 2:
            try_path([(j, t[0]), (i, t[1]), (j, x), (i, A)])
            try_path([(h, t[0]), (i, t[1]), (j, x), (i, A), (h, P[h])])
        if r == 3:
            try_path([(h, t[0]), (j, t[1]), (i, t[2]), (j, x), (i, A), (h, P[h])])
    price = min(best)
    if r == 2:
        assert price[0] in (4, 5)
    else:
        assert price[0] == 2 * r + int(r == 1)
    return r, best[price]


def join(seq):
    a = 0
    for b in seq:
        a |= b
    return a


def solve(P, F, control):
    B = Book(P, F)
    whole = 2**73
    options = B.unused[whole]
    first = read(P, B.H, B.initial)[2]
    witnesses = {}
    counts = Counter()
    anyfirst = None
    for i, j in product(range(first + 1), (60, 65)):
        if i in (60, 65):
            continue
        A = options[0]
        # Check the final plan without assuming either step is legal.
        Q = P[:]
        Q[i], Q[j] = A, P[i]
        z = read(Q, B.H, B.initial)
        if not z or not z[1]:
            continue
        r, path = replay(B, i, j, A)
        key = r, len(path), max(t[2] for t in path)
        counts[key] += len(options)
        witnesses[key] = path
        if not (B.H[P[i]] >> 73 & 1):
            x = B.initial & ~dates(P[:i] + P[i + 1 :], B.H)[0]
            for a, b in permutations(cover(B, x), 2):
                if x & ~(a | b):
                    continue
                q = play(B, [(60, B.unused[a][0]), (65, B.unused[b][0]), (i, A)])
                if q and (
                    not anyfirst or max(z[2] for z in q) < max(z[2] for z in anyfirst)
                ):
                    anyfirst = q
    need = Counter()
    for (k, d, f, b), m in control["73"]:
        if k == 1 and d != 2:
            need[d] += m
    actual = Counter()
    for (r, d, b), m in counts.items():
        actual[-1 if d > 4 else d] += m
    assert need == actual
    return {
        "start": first,
        "addresses": len(options),
        "counts": sorted(counts.items()),
        "examples": sorted(witnesses.items()),
        "other": anyfirst,
    }


def run(times, inputs):
    z = json.loads((inputs / "stages.json").read_text())
    P, L = sources()
    return [solve(P, F, ctrl) for F, ctrl in zip(L, z, strict=True)]
