"""Curry a paired decision diagram exactly, one symbol per side per date."""

from collections import Counter, defaultdict
from functools import cache

from ..fortyseven.common import get
from .allstart import unpack

REQUIRES = ("allstart",)


class Trie:
    def __init__(self):
        self.adj = [()]
        self.ids = {}

    def node(self, R):
        v = tuple(R)
        if v not in self.ids:
            self.ids[v] = len(self.adj)
            self.adj.append(v)
        return self.ids[v]

    def outputs(self, u):
        @cache
        def visit(x):
            if x < 0:
                return Counter({-x: 1})
            z = Counter()
            for a, w in self.adj[x]:
                z.update(visit(w))
            return z

        sizes = visit(u)
        words = {}
        for name in sorted(sizes):
            x = u
            w = []
            while x > 0:
                a, x = next((a, v) for a, v in self.adj[x] if name in visit(v))
                w.append(a)
            words[name] = w
        visit.cache_clear()
        return sizes, words

    def apply(self, x, w):
        for a in w:
            x = next(v for b, v in self.adj[x] if a == b)
        assert x < 0
        return -x


def merge(table, j, yes):
    T, _ = unpack(table)
    P = Trie()

    @cache
    def f(V):
        if V[-1] == 1:
            a, b = V.index(1), V.index(1, 11) - 11
            assert b - a in (0, 1)
            return -(1 + (b - a if yes else 2 * a + (b - a)))
        return P.node((k, f(tuple(T[x].get(k, 0) for x in V))) for k in T[V[-1]])

    x = f(tuple(table["roots"][22 * j : 22 * j + 22]))
    f.cache_clear()
    return P, x


def curry(P, root, side):
    A, B = Trie(), Trie()

    @cache
    def combine(labels, Q):
        if Q[0] < 0:
            assert max(Q) < 0
            return -B.node(zip(labels, (-v for v in Q), strict=True))
        items = []
        for branches in zip(*(A.adj[x] for x in Q), strict=True):
            keys, values = zip(*branches, strict=True)
            assert all(x == keys[0] for x in keys)
            items.append((keys[0], combine(labels, values)))
        return A.node(items)

    @cache
    def visit(x):
        if x < 0:
            # At the last paired letter its cofactor is a scalar
            # terminal, encoded specially in the parent.
            raise AssertionError
        out = defaultdict(list)
        for k, r in P.adj[x]:
            a, b = divmod(k, 1024)
            if side:
                a, b = b, a
            out[a].append((b, r))
        scores = []
        domain = None
        for a, J in sorted(out.items()):
            keys, sons = zip(*J, strict=True)
            if domain is None:
                domain = keys
            assert keys == domain
            if sons[0] < 0:
                assert max(sons) < 0
                scores.append((a, -B.node(J)))
            else:
                scores.append((a, combine(keys, tuple(map(visit, sons)))))
        return A.node(scores)

    u = visit(root)
    counts, words = A.outputs(u)
    visit.cache_clear()
    combine.cache_clear()
    return A, B, u, counts, words


def separate(rows):
    from itertools import combinations

    n = len(rows)
    m = len(rows[0])
    fixed = []
    for k in range(m + 1):
        for S in combinations(range(m), k):
            if len({tuple(row[j] for j in S) for row in rows}) == n:
                fixed.append(S)
        if fixed:
            break
    partitions = [
        sum(1 << j for j, z in enumerate(rows) if z[i] == 2) for i in range(m)
    ]

    @cache
    def adaptive(U):
        if U.bit_count() == 1:
            return 0, U.bit_length() - 1
        return min(
            (
                1 + max(adaptive(U & v)[0], adaptive(U & ~v)[0]),
                [i, adaptive(U & ~v)[1], adaptive(U & v)[1]],
            )
            for i, v in enumerate(partitions)
            if U & v and U & ~v
        )

    value, witness = adaptive((1 << n) - 1)
    return {
        "minimum": k,
        "example": fixed[0],
        "ties": len(fixed),
        "adaptive": value,
        "tree": witness,
    }


def economy(table, j):
    P, root = merge(table, j, True)
    _, x, _u, a, X = curry(P, root, 0)
    _, y, _v, b, Y = curry(P, root, 1)
    R = [[x.apply(i, Y[k]) for k in Y] for i in X]
    assert len(set(map(tuple, R))) == len(a)
    for i, z in enumerate(Y):
        assert [y.apply(z, X[q]) for q in X] == [c[i] for c in R]
    C = list(zip(*R, strict=True))
    assert len(set(C)) == len(b)
    sets = []
    for l, (names, sizes, Q) in enumerate([(X, a, R), (Y, b, C)]):
        sets.append(
            {
                "counts": [sizes[i] for i in names],
                "names": [[table["symbols"][l][q] for q in w] for w in names.values()],
                "probes": separate(Q),
            }
        )
    gain = sum(
        (c - 1) * sets[0]["counts"][i] * sets[1]["counts"][k]
        for i, row in enumerate(R)
        for k, c in enumerate(row)
    )
    return {
        "benefits": [[z - 1 for z in r] for r in R],
        "sides": sets,
        "improved": gain,
    }


def cover(sets):
    """Minimum number of all-one rectangles via maximal closed sets."""
    from itertools import combinations

    _n, m = len(sets), len(sets[0])
    rows = [sum(x << i for i, x in enumerate(z)) for z in sets]
    allcells = sum(x << (m * k) for k, x in enumerate(rows))
    rect = []
    for mask in range(1, 1 << m):
        K = [i for i, v in enumerate(rows) if mask & v == mask]
        if not K:
            continue
        X = (1 << m) - 1
        for i in K:
            X &= rows[i]
        if X == mask:
            rect.append(
                (
                    sum(mask << (m * i) for i in K),
                    K,
                    [j for j in range(m) if mask >> j & 1],
                )
            )
    for k in range(1, len(rect) + 1):
        for config in combinations(range(len(rect)), k):
            u = 0
            for i in config:
                u |= rect[i][0]
            if u == allcells:
                return {
                    "maximal": len(rect),
                    "minimum": k,
                    "example": [rect[i][1:] for i in config],
                }
    raise AssertionError


def separator(B, u, v):
    # The two cofactors have the same domain and different values.
    assert u != v
    L = []
    while u > 0:
        q, r = next((q, r) for q, r in zip(B.adj[u], B.adj[v], strict=True) if q != r)
        assert q[0] == r[0]
        L.append(q[0])
        u, v = q[1], r[1]
    assert v < 0
    return L, -u, -v


def detailed(table, index):
    from gc import collect

    P, root = merge(table, index, False)
    summary = []
    symbols = table["symbols"]
    for side in range(2):
        A, B, _top, sizes, names = curry(P, root, side)
        totals = []
        A.adj.clear()
        A.ids.clear()
        for kind in (0, 1, 2):
            # Recover exact edit price, preparation price or the gain bit.
            Z = Trie()
            V = [0]
            for row in B.adj[1:]:

                def target(x, k=kind, V=V):
                    if x >= 0:
                        return V[x]
                    a, b = divmod(-x - 1, 2)
                    return -(1 + [a, a + b, b][k])

                V.append(Z.node((a, target(b)) for a, b in row))
            counts = Counter()
            sub = defaultdict(list)
            for x, n in sizes.items():
                counts[V[x]] += n
                sub[V[x]].append(x)
            totals.append(
                [
                    len(counts),
                    max(map(len, sub.values())),
                    min(counts.values()),
                    max(counts.values()),
                ]
            )
        cluster = max(sub.values(), key=len)
        x, y = cluster[:2]
        w, a, b = separator(B, x, y)
        assert a % 2 == b % 2 and a != b
        example = [
            [[symbols[side][v] for v in names[i]], 4 + (j - 1) // 2, 4 + j // 2]
            for i, j in [(x, a), (y, b)]
        ]
        summary.append(
            {
                "exact": len(sizes),
                "histogram": sorted(Counter(sizes.values()).items()),
                "smaller": totals,
                "example": example,
                "test": [symbols[1 - side][v] for v in w],
            }
        )
        del A, B, sub, sizes, names
        collect()
    return summary


def run(times, inputs):
    z = get("allstart", inputs)
    out = []
    for j in (0, 1):
        row = economy(z["table"], j)
        assert row["improved"] == z["populations"][j]["improved"]
        row["rectangles"] = cover(row["benefits"])
        row["pricing"] = detailed(z["table"], j)
        assert [x["smaller"][2][0] for x in row["pricing"]] == [
            len(v["names"]) for v in row["sides"]
        ]
        out.append(row)
    return out
