"""Minimum batch width when each constituent edit is billed separately."""

from collections import defaultdict
from functools import cache

from ..fiftythree._batch import matching
from ..fiftythree._cut import bits, weight
from ..fiftythree._swaps import Language


def tensor(A):
    """Marginal masks by date of the current language."""
    F = {A.front[-1]}
    rows = []
    while F != {1}:
        rows.append({x for u in F for x, v in A.nodes[u]})
        F = {v for u in F for x, v in A.nodes[u]}
    return rows


class Project(Language):
    """Forget all unlisted dates, existentially. This can only lower barriers."""

    def __init__(self, L, z, keep):
        self.index = {}
        self.nodes = [(), ()]
        self.sizes = [0, 1]

        @cache
        def drop(i, V):
            if V == {1}:
                return 1
            if i not in keep:
                return drop(i + 1, frozenset(v for u in V for x, v in L.nodes[u]))
            out = defaultdict(set)
            for u in V:
                for x, v in L.nodes[u]:
                    out[x].add(v)
            return self.record(
                tuple((x, drop(i + 1, frozenset(V))) for x, V in sorted(out.items()))
            )

        self.total = drop(0, frozenset([z]))
        self.front = [self.total]
        drop.cache_clear()


class Pairs(Language):
    def __init__(self, M, A, B):
        self.index = {}
        self.nodes = [(), ()]
        self.sizes = [0, 1]
        self.M = M
        self.opts = [dict(row) for row in M.nodes]

        @cache
        def product(a, b):
            if a == 1:
                return 1
            return self.record(
                tuple(
                    ((x, y), product(u, v))
                    for x, u in A.nodes[a]
                    for y, v in B.nodes[b]
                )
            )

        self.front = [product(A.front[-1], B.front[-1])]
        product.cache_clear()

    def diag(self, a):
        @cache
        def common(u):
            if u == 1:
                return ()
            for (x, y), q in self.nodes[u]:
                if x == y and (r := common(q)) is not None:
                    return (x, *r)
            return None

        X = common(a)
        common.cache_clear()
        return X

    def inc(self):
        @cache
        def union(V):
            if len(V) == 1:
                return next(iter(V))
            G = defaultdict(set)
            for u in V:
                for x, v in self.nodes[u]:
                    G[x].add(v)
            return self.record(
                tuple((x, union(frozenset(F))) for x, F in sorted(G.items()))
            )

        @cache
        def walk(w, z, a, b):
            if w <= 1:
                return w if a else 0
            F = defaultdict(set)
            out = self.opts[z]
            for (x, y), u in self.nodes[w]:
                if x in out and (v := walk(u, out[x], -1 if a else 0, 0)):
                    F[x, y].add(v)
                if a < 0:
                    continue
                for A in bits(x & ~y) if not a else ([a] if x & ~y & a else []):
                    for B in bits(y & ~x) if not a else ([b] if y & ~x & b else []):
                        g = x ^ A ^ B
                        if g in out and (v := walk(u, out[g], A, B)):
                            F[g, y].add(v)
            return self.record(
                tuple((y, union(frozenset(V))) for y, V in sorted(F.items()))
            )

        u = walk(self.front[-1], self.M.total, 0, 0)
        self.front.append(u)
        union.cache_clear()
        walk.cache_clear()
        return u

    def trace(self, end):
        """Backtrack, retaining the chosen endpoint through the whole run."""

        @cache
        def before(w, t, a, b):
            if w == 1:
                return () if a else None
            g = X[t]
            for (x, y), u in self.nodes[w]:
                if y != end[t]:
                    continue
                if x == g:
                    v = before(u, t + 1, -1 if a else 0, 0)
                else:
                    r = x & ~g
                    s = g & ~x
                    if (
                        (r | s).bit_count() != 2
                        or (r | s) & ~(x ^ y)
                        or (a and (r, s) != (a, b))
                    ):
                        continue
                    v = before(u, t + 1, r, s)
                if v is not None:
                    return (x, *v)
            return None

        X = end
        ops = []
        for q in reversed(self.front[:-1]):
            prev = before(q, 0, 0, 0)
            assert prev is not None
            diff = [
                (i, x & ~y, y & ~x) for i, (x, y) in enumerate(zip(prev, X)) if x != y
            ]
            a, r, s = diff[0]
            b = diff[-1][0]
            assert diff == [(t, r, s) for t in range(a, b + 1)]
            ops.append((a, b, r, s))
            X = prev
            before.cache_clear()
        return X, ops[::-1]


def batch(P, limit):
    if (q := P.diag(P.front[-1])) is not None:
        return [P.sizes[P.front[-1]]], q
    sizes = [P.sizes[P.front[-1]]]
    while limit is None or len(sizes) <= limit:
        u = P.inc()
        sizes.append(P.sizes[u])
        if not u:
            return sizes, None
        if (d := P.diag(u)) is not None:
            return sizes, d
    return sizes, None


def shortest(M, A, B, limit):
    U, V = tensor(A), tensor(B)
    K = [i for i, (s, t) in enumerate(zip(U, V)) if s.isdisjoint(t)]
    rec = {}
    if K:
        J = Pairs(
            Project(M, M.total, K),
            Project(A, A.front[-1], K),
            Project(B, B.front[-1], K),
        )
        z, r = batch(J, limit)
        rec["restricted"] = [K, z]
        if r is None:
            return rec, None
    J = Pairs(M, A, B)
    z, r = batch(J, limit)
    rec["full"] = z
    if r is None:
        return rec, None
    return rec, J.trace(r)


def exchanges(P, Q):
    # Minimum number for fixed endpoints without a price constraint.
    D = {frozenset(): (0, ())}
    for x, y in zip(P, Q):
        D = {
            t: min(
                (d + len(t - s), ops + (tuple(sorted(t)),)) for s, (d, ops) in D.items()
            )
            for t in matching(x, y)
        }
    d, O = D[frozenset()]
    opened = {}
    out = []
    for t, row in enumerate(O):
        for k in list(opened):
            if k not in row:
                out.append((opened.pop(k), t - 1, *k))
        for k in row:
            opened.setdefault(k, t)
    assert len(out) == d and not opened
    return out


def price(p, X, ops):
    """Exact minimax on all orders of these disjoint edits."""
    W = weight(p)

    def cost(X):
        return sum(W(y & ~x) for x, y in zip((0, *X), X))

    Y = list(X)
    base = cost(Y)
    F = [(0, ())]
    prev = 0
    for h in range(1, 1 << len(ops)):
        for k in bits(h ^ prev):
            i, j, a, b = ops[k.bit_length() - 1]
            for t in range(i, j + 1):
                Y[t] ^= a | b
        z, R = min((F[h - q][0], (*F[h - q][1], q.bit_length() - 1)) for q in bits(h))
        F.append((max(cost(Y) - base, z), R))
        prev = h
    assert cost(Y) == base
    return F[-1][0], [ops[i] for i in F[-1][1]]


def join(T, i, j):
    a, b = sorted((T[i], T[j]))
    return [a if x == b else x for x in T]
