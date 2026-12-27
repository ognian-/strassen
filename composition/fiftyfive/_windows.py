"""Overlapping displacement windows, final deadlines and paid service."""

from collections import defaultdict
from functools import cache
from itertools import (
    accumulate,
    combinations,
    combinations_with_replacement,
    permutations,
    product,
)

from ..fiftyfour._clauses import minimal


def windows(n, overlap=True):
    W = [
        (a, b, r)
        for a in range(n)
        for b in range(a + 1, n)
        for r in range(1, b - a + 1)
    ]
    for x, y in combinations_with_replacement(W, 2):
        if x[0] == 0 and max(x[1], y[1]) == n - 1 and (x[1] >= y[0]) == overlap:
            yield x, y


def bounds(w, j):
    a, b, r = w
    return (max(a, j - r), min(b, j + r)) if a <= j <= b else (j, j)


class Space:
    def __init__(self, n):
        self.n = n
        self.states = list(permutations(range(n)))
        self.all = (1 << len(self.states)) - 1
        data = [
            [bytearray((len(self.states) + 7) // 8) for j in range(n)] for i in range(n)
        ]
        for i, s in enumerate(self.states):
            for j, x in enumerate(s):
                data[j][x][i // 8] |= 1 << (i % 8)
        self.bits = [[int.from_bytes(b, "little") for b in row] for row in data]
        self.factor = cache(self._factor)
        self.serial = cache(self._serial)

    def _factor(self, w, j, u):
        a, b = bounds(w, u)
        return sum(self.bits[j][a : b + 1])

    def simultaneous(self, x, y):
        z = self.all
        for j in range(self.n):
            if j < x[0] or x[1] < j < y[0] or j > max(x[1], y[1]):
                z &= self.bits[j][j]
            for w in (x, y):
                if w[0] <= j <= w[1]:
                    z &= self.factor(w, j, j)
        return z

    def _serial(self, x, y, early):
        """Match jobs into unused middle positions, propagating all final permutations in parallel."""

        def avoid(i):
            active = {0: self.all}
            for j in range(self.n):
                a, b = bounds(x, j)
                if i is not None:
                    if j == 0:
                        a, b = i, i
                    if j in (2, 4):
                        a = max(i + 1, a)
                V = [(1 << u, self.factor(y, j, u)) for u in range(a, b + 1)]
                new = defaultdict(int)
                for m, z in active.items():
                    for e, h in V:
                        if e & m == 0 and z & h:
                            new[e | m] |= z & h
                active = new
            return active.get((1 << self.n) - 1, 0)

        if not early:
            return avoid(None)
        a, b = bounds(x, 0)
        z = 0
        for i in range(a, b + 1):
            z |= avoid(i)
        return z


def expiry(x):
    """Group by service date, keeping the index of the first expired payment."""
    t = list(accumulate(x, max))
    return tuple(
        tuple(sorted(sum(u <= v + 8 for u in t) for v in x[min(g) : max(g) + 1]))
        for g in [[j for j, y in enumerate(t) if y == w] for w in sorted(set(t))]
    )


@cache
def spectrum(groups):
    """Minimal failed masks. Only the last slot of a tie can face a later cross deadline."""
    B = [0]
    a = 0
    for G in groups:
        b = a + len(G) - 1
        S = set()
        for e in set(G):
            m = sum(
                1 << i for i in range(2 * b, min(2 * b + 2, 31)) if (i + 1) // 2 >= e
            )
            d = sum(k <= a for k in G) - (e <= a)
            for stale in combinations(range(a, b), d):
                S.add(m + sum(3 << (2 * j) for j in stale))
        B = [x | y for x, y in product(B, minimal(S))]
        a = b + 1
    return tuple(sorted(B))


@cache
def aggregate(S):
    if len(S) == 1:
        return next(iter(S))
    return tuple(sorted(minimal(x for d in S for x in d)))


def subset(x, y):
    return all(any(q & b == q for q in y) for b in x)


def shape(a, b, c):
    if a == b == c:
        return "="
    if a == b:
        return "X"
    if a == c:
        return "Y"
    if b == c:
        return "=" + "+"
    if subset(b, c):
        return "<"
    if subset(c, b):
        return ">"
    return "!"


def optimum(G, c):
    """Price backwards with one token for every retained piece live at this service."""

    @cache
    def best(gs, i, v, k, h):
        read = int(v <= i)
        price = read * (16 - k)
        if i == 0:
            return price if read + len(h) <= c else 9999
        z = 9999
        for u in set(gs[-1]):
            x = list(gs[-1])
            x.remove(u)
            g = gs[:-1] + ((tuple(x),) if x else ())
            read2 = int(u <= i)
            slack = c - read - read2 - len(h)
            if slack < 0:
                continue
            for m in range(1 + slack * read2):
                # Stepping back one service removes pieces whose expiry was exactly i.
                H = tuple(sorted(e for e in h + (u,) * m if e < i))
                z = min(z, price + read2 * (16 - m) + best(g, i - 1, u, m, H))
        return z

    ans = 9999
    for v in set(G[-1]):
        x = list(G[-1])
        x.remove(v)
        g = G[:-1] + ((tuple(x),) if x else ())
        for k in range(c if v <= 15 else 1):
            ans = min(ans, best(g, 15, v, k, (v,) * k))
    best.cache_clear()
    return ans


@cache
def cost(pat):
    return tuple(optimum(pat, c) for c in (2, 3))
