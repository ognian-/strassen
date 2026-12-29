"""Zero-error prices behind the entropy flag comparison.

All channels here send a symbol and require exact answers, except for the
explicit one-copy incidence error table. No numerical entropy estimates.
"""

from collections import Counter
from itertools import combinations, product

from .chambers import POINTS, incidence

LINES = {i: frozenset(x for x in POINTS if incidence(x, i)) for i in POINTS}


def partitions(n):
    def extend(s):
        if len(s) == n:
            yield s
        else:
            for i in range(max(s) + 2):
                yield from extend(s + (i,))

    yield from extend((0,))


def partitions_panel():
    # The number of correct flags, assuming the best decoder, equals the
    # sum of the numbers of distinct colours on the individual lines.
    r = {}
    stats = Counter()
    for s in partitions(7):
        a = max(s) + 1
        counts = [len({s[i - 1] for i in L}) for L in LINES.values()]
        stats[a] += 1
        if a not in r:
            r[a] = [0, 0]
        r[a][0] = max(r[a][0], sum(counts))
        r[a][1] = max(r[a][1], counts.count(3))
    assert sum(stats.values()) == 877
    assert [r[i][0] for i in range(1, 8)] == [7, 13, 17, 18, 19, 20, 21]
    assert r[3][1] == 4
    return [[a, stats[a], *r[a]] for a in range(1, 8)]


def slices():
    by_size = {}
    for n in range(1, 8):
        new = [
            tuple(i for i, L in LINES.items() if len(L.intersection(T)) == 1)
            for T in combinations(POINTS, n)
        ]
        by_size[n] = [len(new), max(map(len, new))]
        # A small transversal appearing in at least four hyperplanes
        # forces a whole affine half of the punctured binary cube.
        if n <= 2:
            for z in new:
                if len(z) >= 4:
                    assert len(z) == 4 and any(
                        set(z).isdisjoint(L) for L in LINES.values()
                    )
    assert by_size[2] == [21, 4]
    return [[i, *row] for i, row in by_size.items()]


def palette(point, center=1):
    if point == center:
        return None
    d = sorted({min(x, x ^ center) for x in POINTS if x != center})
    return d.index(min(point, point ^ center)), int(point > (point ^ center))


def encode(a, b, mode):
    x = palette(a)
    y = palette(b)
    if mode == 0:
        return 3 * x[0] + y[0]
    if mode == 2:
        return 3 * (2 if x is None else x[1]) + (2 if y is None else y[1])
    if x is None:
        return y[0]
    if y is None:
        return x[0]
    return 3 + 2 * ((x[0] + y[0]) % 3) + (x[1] ^ y[1])


def mixed():
    usage = Counter()
    for u, v in product(LINES.values(), repeat=2):
        t = int(1 in u) + int(1 in v)
        out = sorted(encode(a, b, t) for a, b in product(u, v))
        assert out == list(range(9))
        usage[t] += 1
    assert [usage[t] for t in range(3)] == [16, 24, 9]
    return [usage[t] for t in range(3)]


def bit(i, j, r):
    val = (i & j & ((1 << r) - 1)).bit_count()
    if r < 3:
        val += (i >> r) + (j >> r)
    return val % 2


def cliques():
    summaries = []
    for r in range(4):
        # For ranks 0,1,2 we obstruct the zero class and for 3 the one class.
        b = int(r == 3)
        E = [(i, j) for i, j in product(POINTS, repeat=2) if bit(i, j, r) == b]
        edge = {}
        for i, j in E:
            for x, y in combinations(sorted(product(LINES[i], LINES[j])), 2):
                edge[x, y] = edge[y, x] = (i, j)
        adj = {v: [] for v in product(POINTS, repeat=2)}
        for x, y in edge:
            adj[x].append(y)

        def search(points, k, graph=adj):
            if k == 0:
                return []
            while len(points) >= k:
                x = points.pop()
                res = search([u for u in points if u in graph[x]], k - 1)
                if res is not None:
                    return [x] + res
            return None

        clique = search(sorted(adj, key=lambda v: len(adj[v])), 10)
        assert clique and len(set(clique)) == 10
        assert all((x, y) in edge for x, y in combinations(clique, 2))
        summaries.append([r, b, len(E), clique])
    return summaries


def projective(q, d):
    # Prime fields only for the finite check.
    assert q in (2, 3, 5, 7)
    return [
        (0,) * i + (1,) + a
        for i in range(d)
        for a in product(range(q), repeat=d - i - 1)
    ]


def normalize(q, x):
    i = next((v for v in x if v), None)
    if i is None:
        return None
    c = pow(i, -1, q)
    return tuple(c * v % q for v in x)


def feedback(q, d):
    pts = projective(q, d)
    n = len(pts)
    k = (n - 1) // q
    a = Counter()
    pencils = Counter()
    for u in pts:
        line = [
            v for v in pts if sum(x * y for x, y in zip(u, v, strict=True)) % q == 0
        ]
        assert len(line) == k
        for i in range(d - 2):
            colors = {normalize(q, v[:i] + v[i + 1 :]) for v in line}
            if None not in colors and len(colors) == k:
                a[i] += 1
        j = next((i for i in range(d - 2) if u[i]), d - 2)
        pencils[j] += 1
        if j == d - 2:
            # Distinct singletons on the common space, with the same complement
            # labels reused independently on each of the pencil leaves.
            cs = {(v[-2:] == (0, 0), normalize(q, v[-2:] + v[:-2])[2:]) for v in line}
        else:
            cs = {normalize(q, v[:j] + v[j + 1 :]) for v in line}
        assert None not in cs and len(cs) == k
    assert all(a[i] == q ** (d - 1) for i in range(d - 2))
    assert [pencils[i] for i in range(d - 1)] == [
        q ** (d - 1 - i) for i in range(d - 2)
    ] + [q + 1]
    return [q, d, n, k, q ** (d - 1), [pencils[i] for i in range(d - 1)]]


def spread(q):
    # The two-coordinate extension uses w^2 = a*w + b.
    a, b = (
        (1, 1)
        if q == 2
        else (0, next(t for t in range(2, q) if all(i * i % q != t for i in range(q))))
    )
    pts = projective(q, 4)
    lines = []
    for c, d in product(range(q), repeat=2):
        line = {
            v
            for v in pts
            if v[2:]
            == ((c * v[0] + b * d * v[1]) % q, (c * v[1] + d * v[0] + a * d * v[1]) % q)
        }
        lines.append(line)
    lines.append({v for v in pts if v[:2] == (0, 0)})
    assert all(len(line) == q + 1 for line in lines)
    assert Counter(v for line in lines for v in line) == Counter(pts)
    m = (q * q + 1) // 2
    used = []
    for f in (lines[:m], lines[-m:]):
        used.append({v: i for i, line in enumerate(f) for v in line})
    for u in pts:
        h = [v for v in pts if sum(x * y for x, y in zip(u, v, strict=True)) % q == 0]
        assert any(len({s.get(v, v) for v in h}) == len(h) for s in used)
    n = len(pts)
    low = n - max(t for t in range(n) if 2 * (t + (t + q - 1) // q) <= n)
    assert low == n - q * m
    return [q, n, q * q + q + 1, low, m]


def cycle():
    # A vertex of the five-cycle is the message. An incident edge is
    # disclosed only to the decoder.
    E = [(i, (i + 1) % 5) for i in range(5)]

    def valid(s):
        return all(s[i] != s[j] for i, j in E)

    assert min(max(s) + 1 for s in partitions(5) if valid(s)) == 3
    for A, B in product(E, repeat=2):
        assert len({(i + 2 * j) % 5 for i, j in product(A, B)}) == 4

    # Exhaust the independence number of the strong square.
    def can_share(u, v):
        return any((i - j) % 5 in (2, 3) for i, j in zip(u, v, strict=True))

    def extend(X):
        best = 0
        while len(X) > best:
            x = X.pop()
            best = max(best, 1 + extend([y for y in X if can_share(x, y)]))
        return best

    independent = extend(list(product(range(5), repeat=2)))
    assert independent == 5
    return [3, 5, independent]


def run():
    # Strict finite inequalities used for the anchor proof.
    for q in (2, 3, 4, 5, 7, 8, 11):
        for d in range(3, 81):
            r = d - 2
            assert sum((r - i + 1) * q**i for i in range(1, r + 1)) < q**d
    return {
        "one_palette": partitions_panel(),
        "transversals": slices(),
        "two_copies": mixed(),
        "obstructions": cliques(),
        "pencils": [
            feedback(q, d)
            for q, d in [
                (2, 3),
                (2, 4),
                (2, 5),
                (2, 6),
                (2, 7),
                (3, 3),
                (3, 4),
                (3, 5),
                (5, 3),
                (5, 4),
            ]
        ],
        "dimension_four": [spread(q) for q in (2, 3, 5, 7)],
        "pentagon": cycle(),
        "hilbert": [
            [q, 3 * (q + 1) - 2, 2 * (q + 1)] for q in (2, 3, 4, 5, 7, 8, 9, 11)
        ],
    }
