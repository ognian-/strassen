"""Stationary reverse-edge pricing for arbitrary ordered receipt lists."""

from collections import Counter
from itertools import pairwise, permutations

from ._meter import dist, matching, max_match, premium
from ._service import instances
from .common import old


def shortest(G, T, origins, reverse=()):
    P = {a: [a] for a in origins}
    queue = list(origins)
    for a in queue:
        if a in T:
            continue
        L = G[a]
        if reverse and a == reverse[0]:
            L = L | {reverse[1]}
        for b in sorted(L):
            if b not in P:
                P[b] = P[a] + [b]
                queue.append(b)
    return P


def geodesic(a, b, x, y, mode):
    if (a[1], b[1]) != (y[1], x[1]):
        return False
    s, t = a[0], b[0]
    h, k = a[2], b[2]
    if mode:
        return (
            (a == y and t != 2 and k >= 2)
            or (b == x and s != 2 and h >= 2)
            or (a == y and b == x)
        )
    ordinary = (s == 2 or t == 2) and not (h == 1 and k <= 2 or h == k == 4)
    corner = (h, k) == (2, 1) and s in (3, 11) and t in (1, 9)
    return ordinary or corner


def analyze(G, orig, seed, x, y, mode, control):
    T = orig - seed
    V = sorted(set(G) - T)
    rid = {z: i for i, z in enumerate(V)}
    F = {a[1] for a in orig}
    assert all(G[a] - T and all(a in G[b] for b in G[a]) for a in V)
    P = {a: shortest(G, T, [a]) for a in V}
    to = {a: min((p for t, p in P[a].items() if t in T), key=len) for a in V}
    pre = shortest(G, T, sorted(seed))[x]
    assert all(a[1] in F for a in pre)
    d = {a: {b: len(P[a][b]) - 1 for b in V} for a in V}
    assert d[y][x] == 2
    # Retain exactly one other inventory kind by visiting the registered head.
    one = {a for a in V if a[1] == y[1]}
    stock = one | {a for a in G if a[1] in F}
    assert len({a[1] for a in G} - F) == 2 and len(one) == 72
    D = {u: G[u] & stock for u in stock}
    for a in V:
        if a not in stock:
            continue
        R = shortest(D, T, [a], (y, x))
        if a not in one:
            assert not set(R) & (T | one)
            continue
        assert min(len(p) for u, p in R.items() if u in T) == len(to[a])
        assert all(len(R[b]) - 1 == d[a][b] for b in one)
        assert G[a] & one
    S = {}
    ties = 0
    for a in V:
        R = shortest(G, T, [a], (y, x))
        assert min(len(p) for u, p in R.items() if u in T) == len(to[a])
        assert d[a][y] + 1 + len(to[x]) > len(to[a])
        used = set()
        for b in V:
            e = d[a][b] - d[a][y] - 1 - d[x][b]
            assert e <= 1 and len(R[b]) - 1 == d[a][b] - max(0, e)
            assert (e == 1) == geodesic(a, b, x, y, mode)
            if e == 1:
                assert d[a][x] == d[a][y] + 2 and d[y][b] == d[x][b] + 2
                assert (y, x) in pairwise(R[b])
                used.add(b)
            ties += e == 0
        S[a] = frozenset(used)
    assert not {a for a in V if S[a]} & set().union(*S.values())
    strict = {rid[(a, tuple(b), d)] for (a, b, d), *r in control["strict"]}
    assert strict == {rid[b] for b in S[y]}

    def cost(b):
        return len(pre) + d[y][b] + len(to[b]) - 1

    second = [
        [rid[b], 1 + int(b not in one), cost(b), int(b in S[y])] for b in V if b != y
    ]
    H = Counter()
    for a, b in permutations([c for c in V if c != y], 2):
        H[1 + int(a not in one or b not in one), int(a in S[y]), int(b in S[a])] += 1
    # Price the second and third receipts in either order.
    flexible = Counter()
    for a, b in permutations([c for c in V if c != y], 2):
        if a > b:
            continue

        def bill(z, t):
            return d[y][z] + d[z][t] + len(to[t]) - 1

        z1, z2 = bill(a, b), bill(b, a)
        p, q = int(a in S[y]) + int(b in S[a]), int(b in S[y]) + int(a in S[b])
        gain = min(z1, z2) - min(z1 - p, z2 - q)
        flexible[1 + int(a not in one or b not in one), gain, max(p, q)] += 1
    M = matching(V, S, y)
    maxset = max_match(V, S, y)
    assert len(maxset) + 1 == len(M[0]) and M[1][-1] > 0 and maxset[0][0] == y
    # Concatenate a maximum matching and physically replay both routes.
    marks = [u for e in maxset for u in e]
    assert len(set(marks)) == len(marks)
    paths = []
    for reuse in (False, True):
        L = pre + [y]
        for a, b in pairwise(marks):
            if reuse and b in S[a]:
                L.extend(P[a][y][1:] + P[x][b])
            else:
                L.extend(P[a][b][1:])
        L += to[marks[-1]][1:]
        assert not T.intersection(L[:-1]) and L[-1] in T
        e = Counter((a, b) for a, b in pairwise(L) if b not in G[a])
        assert e == Counter({(x, y): 1, (y, x): reuse * len(maxset)})
        paths.append(L)
    assert len(paths[0]) - len(paths[1]) == len(maxset)
    frontier = {}
    for k in range(len(V)):
        C = dist(len(V) - 1, k, *M)
        top = max(i for i, c in enumerate(C) if c)
        assert top == min((k + 1) // 2, len(maxset))
        if k <= 2 * len(maxset) or k in (36, 72, 213):
            frontier[k] = C
    assert frontier[1] == [len(second) - len(strict), len(strict)]
    assert frontier[2][1] == sum(v for (i, p, q), v in H.items() if p + q == 1)
    groups = Counter(S.values())
    visibility = Counter(tuple(sorted(rid[a] for a in V if b in S[a])) for b in V)
    machines = [[k, premium(V, S, y, x, one, k)] for k in range(1, len(maxset) + 3)]
    return {
        "coupled": mode,
        "start": rid[y],
        "tail": rid[x],
        "base": pre,
        "sites": V,
        "second": second,
        "third": sorted(H.items()),
        "both": sorted(flexible.items()),
        "tie": ties,
        "patterns": sorted(
            [sorted(rid[a] for a in V if S[a] == r), sorted(rid[b] for b in r)]
            for r in groups
        ),
        "columns": sorted((len(t), n) for t, n in visibility.items()),
        "match": M,
        "witness": [rid[v] for v in marks],
        "paths": paths,
        "selected": frontier,
        "meters": machines,
    }


def run(times, inputs):
    graphs, _ = instances()
    return [analyze(*b, c) for b, c in zip(graphs, old("receipts"), strict=True)]
