"""Conflicts of later destinations at one public square distance."""

from collections import defaultdict

from ..liv_pilot.shells import dist, index, point


def bits(m):
    while m:
        u = m & -m
        yield u.bit_length() - 1
        m ^= u


def mask(S):
    m = 0
    for i in S:
        m |= 1 << i
    return m


def graphs(n):
    P = [point(i + 1) for i in range(n)]
    lists = defaultdict(list)
    for i, p in enumerate(P):
        stars = defaultdict(int)
        for j in range(i + 1, n):
            stars[dist(p, P[j])] |= 1 << j
        for r, A in stars.items():
            lists[r].append(A)
    for r, stars in sorted(lists.items()):
        yield r, stars, edges(n, stars)


def physical(points, r):
    """Actual earlier spiral centres for a sparse set of destinations."""
    d = defaultdict(int)
    offsets = [
        (x, y)
        for x in range(-r, r + 1)
        for y in range(-r, r + 1)
        if max(abs(x), abs(y)) == r
    ]
    for i, (x, y) in enumerate(points):
        later = index(x, y)
        for a, b in offsets:
            k = index(x + a, y + b)
            if k < later:
                d[k] |= 1 << i
    return d, edges(len(points), d.values())


def edges(n, stars):
    G = [0] * n
    for H in stars:
        for i in bits(H):
            G[i] |= H ^ (1 << i)
    return G


def valid(G, C):
    return all(C & ~G[i] == 1 << i for i in bits(C))


def greedy(G, rule=0, X=None):
    if X is None:
        X = mask(i for i, g in enumerate(G) if g)
    C = 0
    while X:

        def score(j, X=X):
            d = G[j].bit_count()
            return (G[j] & X).bit_count(), (d, -d, j, -j)[rule], -j

        v = max(bits(X), key=score)
        C |= 1 << v
        X &= G[v]
    return C


def largest(G):
    return max((greedy(G, k) for k in range(4)), key=int.bit_count)


def colour(G, C=0):
    """Greedy upper certificate. A seed clique can be given distinguished names."""
    assert valid(G, C)
    n = len(G)
    ans = [0] * n
    seen = {i: 0 for i, g in enumerate(G) if g or (C >> i) & 1}
    degree = [g.bit_count() for g in G]
    S = list(bits(C))
    while seen:
        i = (
            S.pop()
            if S
            else max(seen, key=lambda j: (seen[j].bit_count(), degree[j], -j))
        )
        forbidden = seen.pop(i)
        c = (forbidden + 1) & ~forbidden
        ans[i] = c.bit_length() - 1
        for j in bits(G[i]):
            if j in seen:
                seen[j] |= c
    return ans


def charge(G, A):
    classes = defaultdict(int)
    assert len(A) == len(G)
    for i, h in enumerate(A):
        assert not G[i] & classes[h]
        classes[h] |= 1 << i
    return len(classes)
