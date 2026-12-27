"""Codes on fibres of full radius words, including private prefix restrictions."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, pairwise
from random import Random

import numpy as np

from ._angular import cliques, elements, log_digest, mask, rep
from ._compass import board
from ._tuplereads import sets


def cap(q, binary):
    assert q > 0
    return 1 << (q - 1).bit_length() if binary else q


@cache
def cases(ordered):
    """Key = (legality, remaining length, all radii). Each word lists its receivers."""
    B = board("square")
    links = {}
    for j in range(1, 33):
        D = defaultdict(int)
        for i in range(1, 33):
            D[B.radius(i, j)] |= 1 << (i - 1)
        links[j] = tuple(sorted(D.items()))
    frames = {}
    for t, (X, _) in enumerate(sets()):
        L = defaultdict(dict)
        for word in sorted(X):
            w = word[int(ordered) :]
            if not w:
                continue
            end = tuple(B.radius(i, j) for i, j in pairwise(w))
            if ordered:
                j = word[0]
                allow = ((B.radius(j, w[0]), 1 << (j - 1)),)
            else:
                allow = links[w[0]]
            for r, h in allow:
                F = L[t, len(w), r, *end]
                F[w] = F.get(w, 0) | h
        for key, F in sorted(L.items()):
            v = Counter(F.values())
            q = max(sum(a for h, a in v.items() if h >> i & 1) for i in range(32))
            frames[key] = (q, tuple(sorted(v.items())), tuple(F.items()))
    return frames


def project(U, H):
    d = defaultdict(int)
    for x, w in U:
        if x & H:
            d[x & H] += w
    return tuple(sorted(d.items()))


def common(W):
    return tuple((a, v) for a, v in W if a.bit_count() > 1)


def take(n, used):
    r = 0
    for _ in range(n):
        low = (used + 1) & ~used
        r |= low
        used |= low
    return r


def greedy(W, q, trial):
    # Every name is a bit. The degree and tie rules only search for
    # a positive certificate. Never infer impossibility from this routine.
    z = len(W)
    w = [b for a, b in W]
    adj = [{i for i, (c, x) in enumerate(W) if a & c} for a, b in W]
    p = list(range(z))
    if trial >= 5:
        Random(5700 + trial).shuffle(p)
    avail = set(p)
    neigh = [sum(w[j] for j in L) for L in adj]
    used = [0 for h in W]
    reply = used.copy()
    while avail:

        def score(j):
            u, v, d, t, l, k = (
                used[j].bit_count(),
                w[j],
                neigh[j],
                p[j],
                len(adj[j]),
                W[j][0].bit_count(),
            )
            if trial == 0:
                return u + v, d, -j
            if trial == 1:
                return u, d, -j
            if trial == 2:
                return u + v, l, -j
            if trial == 3:
                return u, k, -j
            if trial == 4:
                return u + v, k, -j
            if trial % 4 == 0:
                return u + v, t
            if trial % 4 == 1:
                return u, t
            if trial % 4 == 2:
                return u + d // 2 + v, t
            return t, 0

        i = max(avail, key=score)
        avail.remove(i)
        a = used[i]
        if a.bit_count() + w[i] > q:
            return None
        r = take(w[i], a)
        for j in adj[i] & avail:
            used[j] |= r
        reply[i] = r
    return reply


@cache
def palette(W, q):
    # Defer positions known to just one receiver. They can fill the unused names there.
    U = common(W)
    for t in range(120):
        r = greedy(U, q, t)
        if r is not None:
            break
    else:
        raise AssertionError((W, q))
    Y = {a: c for (a, v), c in zip(U, r, strict=True)}
    for a, v in W:
        if a not in Y:
            used = 0
            for b, c in Y.items():
                if a & b:
                    used |= c
            Y[a] = take(v, used)
    for a, v in W:
        assert Y[a].bit_count() == v and Y[a].bit_length() <= q
    for a, b in combinations(Y, 2):
        assert not a & b or not Y[a] & Y[b]
    return t, tuple(sorted(Y.items()))


def assign(records, H, q):
    # records carry the receiver mask of each distinct full suffix.
    W = tuple(sorted(Counter(a & H for x, a in records if a & H).items()))
    t, slots = palette(W, q)
    Y = dict(slots)
    answer = []
    D = {}
    for x, a in records:
        a &= H
        if not a:
            continue
        r = Y[a] & -Y[a]
        assert r
        Y[a] ^= r
        i = r.bit_length() - 1
        for j in elements(a):
            assert (j, i) not in D
            D[j, i] = x
        answer.append((x, a, i))
    assert not any(Y.values())
    assert all(D[j, i] == x for x, a, i in answer for j in elements(a))
    return t, answer, len(D)


def conflict(W, q, dual=None):
    if not dual:
        # Intersecting receiver sets make a clique. Use the heaviest
        # maximal clique as a witness whenever it exceeds the budget.
        G = [mask(j for j, (b, u) in enumerate(W) if a & b) for a, v in W]
        t, C = max((sum(W[i][1] for i in elements(k)), k) for k in cliques(G))
        assert t > q
        return [1, t, [W[j][0] for j in elements(C)]]
    D, L = dual
    assert len(W) == len(L) and min(L) >= 0
    # Each single colour can be used on a disjoint family of receiver sets.
    G = [
        mask(j for j, (b, u) in enumerate(W) if i == j or not a & b)
        for i, (a, v) in enumerate(W)
    ]
    t = max(sum(L[j] for j in elements(C)) for C in cliques(G))
    z = sum(v * w for (_, v), w in zip(W, L, strict=True))
    assert t == D and z > q * D
    return [D, z, [[a, v, w] for (a, v), w in zip(W, L, strict=True) if w]]


def triple_proof(R):
    # A clique made of all words available to at least two of three receivers.
    # Work in slabs so long symbolic paths do not need a large dense full matrix.
    I = np.array(list(combinations(range(32), 3)))
    L = sorted({h for _, q, U in R for h, a in U if h.bit_count() >= 2})
    M = np.zeros((len(L), len(I)), dtype=np.int16)
    for i, h in enumerate(L):
        M[i] = (
            np.array([(h >> j) & 1 for j in range(32)], dtype=np.int8)[I].sum(axis=1)
            >= 2
        )
    pos = {h: i for i, h in enumerate(L)}
    alive = np.arange(len(I))
    proof = {}
    for start in range(0, len(R), 16):
        S = R[start : start + 16]
        A = np.zeros((len(S), len(L)), dtype=np.int16)
        for j, (key, q, U) in enumerate(S):
            assert sum(v for a, v in U) < 32768
            for a, v in U:
                if a in pos:
                    A[j, pos[a]] = v
        T = A @ np.ascontiguousarray(M[:, alive])
        ok = np.zeros(len(alive), dtype=bool)
        for j, (key, q, U) in enumerate(S):
            hit = (T[j] > q) & ~ok
            for p in np.flatnonzero(hit):
                h = mask(map(int, I[alive[p]]))
                bound = sum(v for a, v in U if (a & h).bit_count() >= 2)
                assert bound == T[j, p] and bound > q
                proof[h] = (key, q, bound)
            ok |= hit
        alive = alive[~ok]
    return proof


def show(proof):
    h, minimal = min(proof.items(), key=lambda z: (len(z[1][0]), z[1][0], z[0]))
    return {
        "size": len(proof),
        "digest": log_digest(sorted(proof.items())),
        "first": [rep([h])[0], minimal],
    }
