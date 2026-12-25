"""Atomic edits formed by disjoint interval changes on a complete schedule."""

from collections import defaultdict
from functools import cache
from itertools import permutations

from ._cut import bits
from ._swaps import Language


def matching(x, y):
    # A set of atomic replacements, with no staging token.
    u = tuple(bits(x & ~y))
    v = tuple(bits(y & ~x))
    return tuple(frozenset(zip(u, P)) for P in permutations(v))


class Batch(Language):
    def __init__(self, G, start, width):
        super().__init__(G, start)
        self.width = width
        self.options = cache(matching)

    def advance(self):
        if self.closed:
            return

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
        def walk(i, w, p, s, left):
            if w <= 1:
                return w
            choices = defaultdict(set)
            for x, u in self.nodes[w]:
                for y in self.adj[i][p]:
                    if x == y and left == 0:
                        choices[y].add(u)
                        continue
                    if (x ^ y).bit_count() > 2 * (len(s) + left):
                        continue
                    for t in self.options(x, y):
                        r = left - len(t - s)
                        if r < 0:
                            continue
                        v = walk(i + 1, u, y, t, r)
                        if v:
                            choices[y].add(v)
            return self.record(
                tuple((y, union(frozenset(V))) for y, V in sorted(choices.items()))
            )

        u = walk(0, self.front[-1], 0, frozenset(), self.width)
        self.closed = u == self.front[-1] or u == self.total
        if self.front[-1] != u:
            assert self.sizes[u] > self.sizes[self.front[-1]]
            self.front.append(u)
        union.cache_clear()
        walk.cache_clear()

    def trail(self, k, out):
        @cache
        def back(i, w, s, left):
            if w == 1:
                return ()
            y = out[i]
            for x, u in self.nodes[w]:
                if (x ^ y).bit_count() > 2 * (len(s) + left):
                    continue
                for t in self.options(x, y):
                    r = left - len(t - s)
                    if r < 0:
                        continue
                    if (v := back(i + 1, u, t, r)) is not None:
                        return ((x, t), *v)

        moves = []
        for j in reversed(range(k)):
            P = back(0, self.front[j], frozenset(), self.width)
            assert P is not None
            out = tuple(x for x, t in P)
            intervals = []
            open_ = {}
            for i, (_, s) in enumerate((*P, (0, set()))):
                for a, b in sorted(open_.keys() - s):
                    intervals.append((open_.pop((a, b)), i - 1, a, b))
                for t in s:
                    open_.setdefault(t, i)
            assert 0 < len(intervals) <= self.width
            moves.append(sorted(intervals))
            back.cache_clear()
        return moves[::-1]
