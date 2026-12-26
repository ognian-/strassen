"""Independent two-pair graph using the actual long entries. Keep intact addresses."""

from collections import Counter
from heapq import heappop, heappush
from itertools import groupby

import numpy as np

from ..fiftythree._pairing import graph
from ..fiftythree.rigidboxes import evaluation
from ._paired import canonical, factors
from .common import old


def tensor(t):
    s, b, w = t
    bw = sum(b << (8 * i) for i in range(8) if w >> i & 1)
    return sum(bw << (64 * i) for i in range(4) if s >> i & 1)


def edges(F):
    # All local transvections, including the two orderings.
    for i, (s, b, w) in enumerate(F):
        for j, (r, u, v) in enumerate(F):
            if s != r or i == j:
                continue
            G = list(F)
            G[i] = (s, b, w ^ v)
            G[j] = (s, u ^ b, v)
            assert tensor(G[i]) ^ tensor(G[j]) == tensor(F[i]) ^ tensor(F[j])
            yield tuple(sorted(G)), v.bit_count() + b.bit_count(), 0
    # Test every subset of affected labels by its actual tensor change.
    for i, j in [(2, 3), (3, 2)]:
        touched = []
        for s, terms in groupby(enumerate(F), lambda u: u[1][0]):
            W = 0
            d = 0
            edits = []
            for n, t in terms:
                _, b, w = t
                db = ((b >> i) & 17) << j
                dw = ((w >> j) & 17) << i
                if db or dw:
                    G = (s, b ^ db, w ^ dw)
                    d += db.bit_count() + dw.bit_count()
                    W ^= tensor(t) ^ tensor(G)
                    edits.append((n, G))
            if edits:
                touched.append((d, W, edits))

        # Meet the two halves by equal change, including the empty halves.
        def all_sums(part):
            choices = [(0, 0, [])]
            for d, x, e in part:
                choices += [(a + d, b ^ x, c + e) for a, b, c in choices]
            return choices

        p = len(touched) // 2
        left = {}
        for d, w, e in all_sums(touched[:p]):
            left.setdefault(w, []).append((d, e))
        full = sum(d for d, w, e in touched)
        for a, w, f in all_sums(touched[p:]):
            for b, e in left.get(w, ()):
                if a + b == 0:
                    continue
                G = list(F)
                for k, t in f + e:
                    G[k] = t
                # Class 2 changes label 15 alone, 3 is a proper partial common move.
                tag = (
                    1
                    if a + b == full
                    else (2 if all(t[0] == 15 for k, t in f + e) else 3)
                )
                yield tuple(sorted(G)), a + b, tag


def goals(F):
    n, E = graph(F, 4, True)
    if n == 1:
        return 0
    assert n == 2
    P = [{i} for i in range(len(F))]
    for i, j in E:
        block = P[i] | P[j]
        for k in block:
            P[k] = block
    for J in P:
        mask = 0
        for j in J:
            _s, b, w = F[j]
            mask |= b | w
        z = (mask | (mask >> 4)) & 15
        if (z & 3).bit_count() != 1:
            return 1
    return 2


def shortest(A, allow, dist):
    d = dist.copy()
    H = [(v, i) for i, v in enumerate(d) if v < 100000]
    from heapq import heapify

    heapify(H)
    while H:
        u, i = heappop(H)
        if u != d[i]:
            continue
        for j, price, k in A[i]:
            if k in allow and u + price < d[j]:
                d[j] = u + price
                heappush(H, (d[j], j))
    return d


def example():
    F = [
        [np.array(t) for t in row]
        for row in old("tradeoff")["pairing"]["connected"]["terms"]
    ]
    Z = tuple(sorted(factors(F)))
    T = evaluation(F)
    price = int(np.count_nonzero(F[6][1]) + np.count_nonzero(F[0][2]))
    F[0][1] -= F[6][1]
    F[6][2] += F[0][2]
    assert np.array_equal(evaluation(F), T)
    assert sorted(factors(F)) == sorted(factors(canonical((1, 1))))
    assert max(np.max(abs(v)) for t in F for v in t) == 1
    return Z, price


def case(c):
    F = tuple(sorted(factors(canonical(c))))

    def swap(x):
        return (x & 51) | ((x & 68) << 1) | ((x & 136) >> 1)

    M = tuple(sorted((s, swap(b), swap(w)) for s, b, w in F))
    states = [F]
    index = {F: 0}
    A = []
    for G in states:
        row = []
        for H, v, k in edges(G):
            if H not in index:
                index[H] = len(states)
                states.append(H)
            row.append((index[H], v, k))
        A.append(row)
    assert all((i, v, k) in A[j] for i, L in enumerate(A) for j, v, k in L)
    masks = list(map(goals, states))

    def init(predicate):
        return [0 if predicate(i) else 100000 for i in range(len(A))]

    free = init(lambda i: masks[i] >= 1)
    fixed = init(lambda i: masks[i] >= 2)
    physical = init(lambda i: states[i] in (F, M))
    ordinary = {0, 1}
    any_move = {0, 1, 2, 3}
    loc = shortest(A, {0}, free)
    enhanced = shortest(A, {0, 2}, free)
    vals = {
        "fixed": shortest(A, {0}, fixed),
        "free": loc,
        "origin": shortest(A, ordinary, fixed),
        "origin_first": shortest(A, {1}, shortest(A, {0}, fixed)),
        "physical": shortest(A, ordinary, physical),
        "physical_first": shortest(A, {1}, shortest(A, {0}, physical)),
        "physical_subset": shortest(A, any_move, physical),
        "enhanced": enhanced,
        "subset": shortest(A, any_move, free),
        "subset_first": shortest(A, {1, 3}, enhanced),
        "addressed": shortest(A, ordinary, init(lambda i: i == 0)),
        "addressed_subset": shortest(A, any_move, init(lambda i: i == 0)),
    }
    assert shortest(A, ordinary, free) == loc
    assert max(map(max, vals.values())) < 100000
    bills = {k: sorted(Counter(D).items()) for k, D in vals.items()}
    for name in ("", "_subset"):
        bills["addressed_extra" + name] = sorted(
            Counter(
                a - b
                for a, b in zip(
                    vals["addressed" + name], vals["physical" + name], strict=True
                )
            ).items()
        )
    sample = None
    if c == (1, 1):
        H, r = example()
        i = index[H]
        sample = {k: V[i] for k, V in vals.items()}
        assert sample["subset"] == r
    return {
        "size": len(A),
        "moves": sorted(Counter(k for row in A for i, v, k in row).items()),
        "prices": bills,
        "example": sample,
    }


def run(times, inputs):
    return {"".join(map(str, c)): case(c) for c in ((1, 1), (0, 1), (0, 2), (0, 3))}
