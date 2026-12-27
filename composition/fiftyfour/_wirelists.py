"""Integral columns shared across all public observations of the suffix."""

from collections import defaultdict
from itertools import combinations
from random import Random

from ._angular import cliques, elements, mask


def maximal(L):
    output = []
    for F in sorted({F for t, F in L}, key=lambda F: (-len(F), F)):
        V = frozenset(F)
        if all(not V <= A for A in output):
            output.append(V)
    return output


def lower(L):
    # Second and later observations are functions of the suffix alone.
    # Within each such class, labels with the same support are interchangeable.
    by = defaultdict(list)
    for t, F in L:
        by[t[2][1:]].append((t, F))
    biggest = []
    seen = set()
    for frames in by.values():
        group = defaultdict(list)
        support = defaultdict(int)
        for i, F in enumerate(maximal(frames)):
            for x in F:
                support[x] |= 1 << i
        assert not seen.intersection(support)
        seen.update(support)
        for x, a in sorted(support.items()):
            group[a].append(x)
        masks = sorted(group)
        G = [mask(j for j, b in enumerate(masks) if a & b) for a in masks]
        for c in cliques(G):
            V = [x for j in elements(c) for x in group[masks[j]]]
            if len(V) > len(biggest):
                biggest = V
    return sorted(biggest)


def first_fit(T, k, trial=0):
    # Include the diagonal for singleton observations.
    G = {}
    for F in T:
        for x in sorted(F):
            G.setdefault(x, set()).update(F)
    weights = list(range(len(G)))
    if trial:
        Random(54600 + trial).shuffle(weights)
    tie = dict(zip(G, weights, strict=True))
    U = {j: set() for j in G}
    N = {}
    while U:
        i = max(U, key=lambda x: (len(U[x]), len(G[x]), -tie[x]))
        z = U.pop(i)
        if len(z) >= k:
            return None
        a = next(j for j in range(k) if j not in z)
        N[i] = a + 1
        for h in G[i]:
            if h in U:
                U[h].add(a)
    return N


def names(L, m):
    if m == 3:
        # Empty prefix. Lists partition all three-letter words.
        S = {x: j for t, F in L for j, x in enumerate(F, 1)}
        assert len(S) == sum(len(F) for t, F in L)
        return S, list(max((F for t, F in L), key=len)), 0
    F = lower(L)
    T = maximal(L)
    for trial in range(256):
        N = first_fit(T, len(F), trial)
        if N:
            return N, F, trial
    raise AssertionError((m, len(F)))


def edge_table(L, d, seed):
    # Add an edge that joins distinct components in every incident row.
    T = maximal(L)
    inv = defaultdict(list)
    for i, R in enumerate(T):
        for x in sorted(R):
            inv[x].append(i)
    rng = Random(seed)
    order = sorted(
        inv, key=lambda i: (-len(inv[i]), -sum(len(T[z]) for z in inv[i]), rng.random())
    )
    DS = [list(range(d + 1)) for R in T]
    freq = [0] * (d + 1)
    pairs = list(combinations(range(d + 1), 2))
    A = {}
    for x in order:
        allow = [DS[i] for i in inv[x]]
        best = float("inf")
        edge = None
        for a, b in pairs:
            if all(U[a] != U[b] for U in allow):
                t = freq[a] + freq[b] + rng.random()
                if t < best:
                    best = t
                    edge = a, b
        if edge is None:
            return None
        a, b = edge
        A[x] = edge
        freq[a] += 1
        freq[b] += 1
        for U in allow:
            old = U[b]
            new = U[a]
            for i, v in enumerate(U):
                if v == old:
                    U[i] = new
    return A


def inverse(F, A, d):
    # Root each component, starting with the ground. Each subtree gives
    # a signed cut evaluating to one on the parent edge and zero elsewhere.
    G = defaultdict(list)
    for x in F:
        a, b = A[x]
        assert 0 <= a < b <= d
        G[a].append((b, x))
        G[b].append((a, x))
    seen = set()
    cuts = {}
    for s in sorted(G):
        if s in seen:
            continue
        parent = {s: (None, None)}
        seen.add(s)
        order = [s]
        for i in order:
            for j, x in G[i]:
                if x == parent[i][1]:
                    continue
                assert j not in seen
                seen.add(j)
                parent[j] = (i, x)
                order.append(j)
        layers = {i: 1 << i for i in order}
        for j in reversed(order[1:]):
            i, x = parent[j]
            cuts[x] = (1 if i < j else -1, layers[j])
            layers[i] |= layers[j]
    assert len(cuts) == len(F)
    assert not any(w & 1 for z, w in cuts.values())
    return cuts


def audit(F, A, cuts):
    for x, (sign, w) in cuts.items():
        for y in F:
            a, b = A[y]
            assert sign * ((w >> b & 1) - (w >> a & 1)) == (x == y)
