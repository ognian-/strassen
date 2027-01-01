"""Simultaneous redesign and the condition for avoiding mixed walks."""

from collections import Counter
from itertools import combinations, pairwise

from ..fiftynine.galleries import contained, lattices
from ..sixty.glue import rank
from ._write import emit
from .issued_hints import choices, priced
from .issued_pairs import (
    complete,
    entries,
    inspect,
    lift,
    link_paths,
    read,
    signature,
    sphere,
    xors,
)


def permutation():
    L = sorted(lattices(2))
    P = []
    for r, d, B in L:
        C = [(y, z + y, x + z) for x, y, z in B]
        P.append(next(i for i, (_, e, A) in enumerate(L) if e == d and contained(C, A)))
    return P


def original(adj, D, z):
    W = read("issued_twelve", 61)["prefix"]
    R = [signature(t, D) for t in W]
    V = range(1, 15)
    labels = {
        i: {
            xors(s & z[i] for j, s in enumerate(R[:8]) if a >> j & 1): a
            for a in range(256)
        }
        for i in V
    }
    old = {i: [labels[i][y & z[i]] for y in R[8:]] for i in V}
    base = {i: xors(old[i]) ^ 255 for i in V}
    pairs = {}
    for i, j in combinations(V, 2):
        if j in adj[i]:
            continue
        L = {0}
        for a, b in zip(old[i], old[j], strict=True):
            L |= {t ^ a ^ b for t in L}
        pairs[i, j] = L
    P, words, Z = entries(adj, D, z, R, labels, pairs)
    hist = Counter()
    remain = []
    for w, B in zip(words, Z, strict=True):
        T = [0] + [base[i] ^ B[i] for i in V]
        hits = [
            (i, j)
            for (i, j), L in pairs.items()
            if T[i] and T[j] and (T[i] in L or T[j] in L)
        ]
        hist[len(hits)] += 1
        if not hits:
            remain.append(w)
    exclusions = []
    for h, p in remain:
        A = R + [signature(lift(adj, P[h], p), D)]
        for i, j in pairs:
            X = z[i] | z[j]
            U = choices(adj, D, z, i, j, 8)
            Y = [v & X for v in A]
            assert rank(Y) == 13
            if not priced(Y, 16, U, 26):
                exclusions.append([h, p, i, j])
                break
    return {"counts": sorted(hist.items()), "survivors": remain, "blocked": exclusions}


def design(adj, D, z):
    P = permutation()
    assert len(set(P)) == 113 and all(
        {P[u] for u in adj[i]} == adj[p] for i, p in enumerate(P)
    )
    H = inspect(adj, D, z)[0]
    W = []
    for p in (7982, 9439):
        T = lift(adj, H[12], p)
        for _ in range(7):
            assert (
                len(T) == 28
                and min(T) >= 15
                and all(a in adj[b] for a, b in pairwise(T + T[:1]))
            )
            W.append(T)
            T = [P[i] for i in T]
        assert T == W[-7]
    Y = [signature(w, D) for w in W]
    assert xors(Y) == 0
    L = [{signature(t, D) & u for t in link_paths(adj, i)} for i, u in enumerate(z)]
    assert all((y & z[i]) in L[i] for i in range(1, 15) for y in Y)
    hist = Counter()
    failures = [[] for _ in Y]
    best = [None for _ in Y]
    for i, j in combinations(range(15), 2):
        U = [v & (z[i] | z[j]) for v in Y]
        r = rank(U)
        n = 14 if i in adj[j] else 16
        assert r >= n - 3
        hist[n, r] += 1
        if n == 14:
            continue
        assert complete(U, 13)
        for k, v in enumerate(U):
            if rank(U + [v & z[i]]) == r:
                failures[k].append([i, j])
            elif best[k] is None:
                for a, b in combinations(sorted(L[i]), 2):
                    if a ^ b != v & z[i]:
                        continue
                    for c in sorted(L[j]):
                        d = c ^ (v & z[j])
                        if d in L[j] and complete(
                            [*U[:k], *U[k + 1 :], a, b, c, d], 16
                        ):
                            best[k] = [i, j, a, b, c, d]
                            break
                    if best[k]:
                        break
    return {
        "walks": W,
        "profile": sorted(hist.items()),
        "fails": failures,
        "examples": best,
        "cycle": P,
        "local": [rank(v & u for v in Y) for u in z],
    }


def run():
    adj, _, _, _, D, _, _, _, z = sphere()
    return {"tests": design(adj, D, z), "old": original(adj, D, z)}


if __name__ == "__main__":
    emit(run)
