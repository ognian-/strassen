"""Independent labelled construction, with each paid deletion tested on actual assignments."""

from collections import Counter
from functools import cache
from itertools import combinations, product

import numpy as np

from ..fortyseven.common import get
from ._anchors import graph
from .common import old


def partitions(n, p):
    def grow(A, m):
        if len(A) == n:
            if m >= 4:
                yield tuple(
                    tuple(j for j, x in enumerate(A) if x == z) for z in range(m)
                )
            return
        for y in range(m + 1):
            yield from grow((*A, y), max(m, y + 1))

    yield from grow(tuple(range(p)), p)


@cache
def trees(U):
    out = []
    for T in combinations(combinations(U, 2), len(U) - 1):
        reach = {U[0]}
        for _ in U:
            for a, b in T:
                if a in reach or b in reach:
                    reach.update((a, b))
        if reach == set(U):
            out.append(T)
    return out


@cache
def reduced(r, p):
    E = [(i, j) for j in range(p, r) for i in range(j)]
    U = 1 << len(E)
    ok = np.zeros(U, dtype=bool)
    for X in product(range(3), repeat=r - p):
        L = (*range(p), *X)
        ok[sum(1 << j for j, (i, k) in enumerate(E) if L[i] != L[k])] = True
    for j in range(len(E)):
        T = ok.reshape((-1, 2, 1 << j))
        T[:, 0] |= T[:, 1]
    bad = ~ok
    for j in range(len(E)):
        T = ok.reshape((-1, 2, 1 << j))
        V = bad.reshape((-1, 2, 1 << j))
        V[:, 1] &= T[:, 0]
    return [
        [e for i, e in enumerate(E) if m >> i & 1] for m in np.where(bad)[0].tolist()
    ]


def price(n, p, *, lifts=False):
    E = [(i, j) for j in range(p, n) for i in range(j)]
    ind = {e: 1 << j for j, e in enumerate(E)}
    words = [(*range(p), *t) for t in product(range(3), repeat=n - p)]
    full = (1 << len(words)) - 1
    equal = {
        h: sum(1 << i for i, w in enumerate(words) if w[a] == w[b])
        for (a, b), h in ind.items()
    }
    todo = Counter()
    valid = set()
    count = Counter()
    for P in partitions(n, p):
        for Q in reduced(len(P), p):
            branches = [
                [ind[tuple(sorted([a, b]))] for a, b in product(P[x], P[y])]
                for x, y in Q
            ]
            for T in product(*(trees(A) for A in P)):
                nodes = [ind[e] for tree in T for e in tree]
                S = sum(nodes)
                W = [equal[a] for a in nodes]
                for H in product(*branches):
                    todo[len(P), len(Q)] += 1
                    # Prefix and suffix of actual satisfying masks.
                    K = [*W, *(full ^ equal[b] for b in H)]
                    sides = [full]
                    for z in K:
                        sides.append(sides[-1] & z)
                    assert not sides[-1]
                    x = full
                    for i in reversed(range(len(K))):
                        if not x & sides[i]:
                            break
                        x &= K[i]
                    else:
                        v = (S, sum(H))
                        assert v not in valid
                        valid.add(v)
                        count[len(K), len(nodes)] += 1
    if lifts:
        return valid
    high = max(i for i, j in count)
    top = sorted(t for s, t in valid if not s and t.bit_count() == high)
    assert count[high, 0] == len(top)
    return E, words, equal, sorted(todo.items()), sorted(count.items()), top


def proofs(n, p, row):
    E, W, F, _, _, top = row
    full = (1 << len(W)) - 1
    L = []
    for t in top:
        order = [1 << i for i in range(len(E)) if t >> i & 1]
        A = []
        for x in order:
            z = full
            for y in order:
                if x != y:
                    z &= ~F[y]
            assert z and not (z & ~F[x])
            A.append([(z & -z).bit_length() - 1, z.bit_count()])
        L.append([t, A])
    return L


def control(n, p, T):
    valid = get("forests", T)["census"]
    r = price(n, p)
    assert dict(r[-2]) == {(q, e): v for (k, h, q, e), v in valid if k == n and p == h}
    if n == 6:
        old_masks = sorted(
            sum(1 << i for i in range(14) if m // 3**i % 3 == 2)
            for m, u in old("quotients")["top"]
        )
        assert old_masks == r[-1]
    return [n, p, r[-3], r[-2], proofs(n, p, r)]


def run(times, inputs):
    # Separately verify all unanchored labelled critical graphs through seven.
    checks = []
    for n in range(4, 8):
        A = reduced(n, 0)
        counts = Counter(len(G) for G in A if len({v for e in G for v in e}) == n)
        _r, C, G = get("cores", inputs)[n - 4]
        assert dict(counts) == {int(k): v for k, v in C.items()}
        for z, aut in G:
            assert sorted(graph(n, z)) in [sorted(g) for g in A]
        checks.append([n, len(A), sorted(counts.items())])
    return {
        "cores": checks,
        "lifts": [control(n, p, inputs) for n, p in [(6, 2), (7, 2), (7, 3)]],
    }
