"""Reduced acyclic automata of optimal schedules at bounded exchange distance."""

from collections import defaultdict


def successors(G):
    out = []
    for row in G:
        M = defaultdict(list)
        for y in sorted(row):
            for x in row[y]:
                M[x].append(y)
        out.append(dict(M))
    return out


class Language:
    """Intern identical suffixes. 0 rejects and 1 accepts the empty word."""

    def __init__(self, G, start):
        self.adj = successors(G)
        self.index = {}
        self.nodes = [(), ()]
        self.sizes = [0, 1]
        self.depth = len(G)
        self.total = self.build()
        v = 1
        for g in reversed(start):
            v = self.record(((g, v),))
        self.front = [v]
        self.closed = v == self.total

    def build(self):
        D = {0: 1}
        for row in reversed(self.adj):
            D = {x: self.record(tuple((y, D[y]) for y in Y)) for x, Y in row.items()}
        return D[0]

    def record(self, row):
        if not row:
            return 0
        if row not in self.index:
            self.index[row] = len(self.nodes)
            self.nodes.append(row)
            self.sizes.append(sum(self.sizes[v] for x, v in row))
        return self.index[row]

    def advance(self):
        if self.closed:
            return
        from functools import cache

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
        def walk(i, w, p, a, b):
            if w <= 1:
                return w
            options = defaultdict(set)
            # a=b=0 before the exchange, otherwise a is the lost
            # and b the new label. The first equal date ends the move.
            for x, u in self.nodes[w]:
                for y in self.adj[i][p]:
                    if x == y:
                        v = u if a else walk(i + 1, u, y, 0, 0)
                    elif a:
                        if x & ~y != a or y & ~x != b:
                            continue
                        v = walk(i + 1, u, y, a, b)
                    elif (x ^ y).bit_count() == 2:
                        v = walk(i + 1, u, y, x & ~y, y & ~x)
                    else:
                        continue
                    if v:
                        options[y].add(v)
            return self.record(
                tuple((y, union(frozenset(V))) for y, V in sorted(options.items()))
            )

        u = walk(0, self.front[-1], 0, 0, 0)
        self.closed = u == self.front[-1] or u == self.total
        if self.front[-1] != u:
            assert self.sizes[u] > self.sizes[self.front[-1]]
            self.front.append(u)
        union.cache_clear()
        walk.cache_clear()

    def trail(self, k, out):
        from functools import cache

        @cache
        def back(i, w, a, b):
            if w == 1:
                return ()
            y = out[i]
            for x, u in self.nodes[w]:
                if x == y:
                    Q = back(i + 1, u, -1, -1) if a else back(i + 1, u, 0, 0)
                elif (
                    a == -1
                    or (x ^ y).bit_count() != 2
                    or a
                    and (x & ~y != a or y & ~x != b)
                ):
                    continue
                else:
                    Q = back(i + 1, u, x & ~y, y & ~x)
                if Q is not None:
                    return (x, *Q)

        moves = []
        for j in reversed(range(k)):
            prev = back(0, self.front[j], 0, 0)
            assert prev is not None
            edits = [
                (i, x & ~y, y & ~x) for i, (x, y) in enumerate(zip(prev, out)) if x != y
            ]
            l, a, b = edits[0]
            r = edits[-1][0]
            assert edits == [(i, a, b) for i in range(l, r + 1)]
            moves.append([l, r, a, b])
            out = prev
            back.cache_clear()
        return moves[::-1]

    def report(self):
        return [
            self.sizes[self.total],
            self.closed,
            [self.sizes[v] for v in self.front],
            len(self.nodes),
        ]


def common(A, B):
    from functools import cache

    @cache
    def nested(u, v):
        if u == 1:
            return 1
        return sum(
            nested(a, b) for x, a in A.nodes[u] for y, b in B.nodes[v] if not y & ~x
        )

    def witness(u, v):
        P = []
        Q = []
        while u != 1:
            x, a, y, b = next(
                (x, a, y, b)
                for x, a in A.nodes[u]
                for y, b in B.nodes[v]
                if not y & ~x and nested(a, b)
            )
            P.append(x)
            Q.append(y)
            u, v = a, b
        return P, Q

    total = nested(A.total, B.total)
    if not total:
        nested.cache_clear()
        return 0, None, None
    k = 0
    while True:
        candidates = []
        for i in range(max(0, k + 1 - len(B.front)), min(len(A.front), k + 1)):
            a, b = A.front[i], B.front[k - i]
            if n := nested(a, b):
                candidates.append((i, n))
        if candidates:
            i, n = candidates[0]
            X, Y = witness(A.front[i], B.front[k - i])
            moves = [A.trail(i, X), B.trail(k - i, Y)]
            nested.cache_clear()
            return total, candidates, moves
        if A.closed and B.closed and k >= len(A.front) + len(B.front) - 2:
            nested.cache_clear()
            return total, [], None
        A.advance()
        B.advance()
        k += 1
