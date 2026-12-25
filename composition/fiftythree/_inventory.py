"""Independent original-sign replay for the structured auxiliary stock search."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fortythree.stock import s


def sparse(v):
    return [[(i + 1) * x for i, x in enumerate(f) if x] for f in v]


def step(h, op):
    take, give = op
    if not h.issuperset(take):
        return None
    t = h.difference(take).union(give)
    if len({s.column(v) for v in t}) == len(h) + len(give) - len(take):
        return t
    return None


def target(live, word):
    q = Counter(live)
    for a, b in word:
        q.subtract(a)
        q.update(b)
    assert all(v in (0, 1) for v in q.values())
    return frozenset(+q)


class Language:
    def __init__(self, live, protected, near):
        # A cache belongs to one instance, including its physical inputs.
        self.code = cache(self.code)
        self.decode = cache(self.decode)
        self.returns = cache(self.returns)
        self.live = frozenset(live)
        self.protected = frozenset(protected)
        self.near = near

        def neg(f):
            return tuple(-x for x in f)

        F = sorted(f for f in near if f < neg(f))
        assert len(F) == 81
        self.factors = F + list(map(neg, F))
        self.index = {f: i for i, f in enumerate(self.factors)}
        assert set(self.index) == set(near)
        for f in near:
            assert set(near[f]) == {g for g in near if s.prior.old.sub(f, g) in near}

    def code(self, v):
        c = [self.index[f] for f in v]
        t = sum((x % 81) << (7 * j) for j, x in enumerate(c)) | (
            (sum(x // 81 for x in c) % 2) << 21
        )
        assert v == self.decode(t)
        return t

    def decode(self, t):
        assert 0 <= t < 1 << 22
        c = [(t >> (7 * j)) % 128 for j in range(3)]
        assert max(c) < 81
        c[2] += 81 * (t >> 21)
        return tuple(self.factors[x] for x in c)

    def returns(self, v):
        pairs = set()
        p = s.prior
        for j in range(3):
            for y in self.near[v[j]]:
                z = p.old.sub(v[j], y)
                if y >= z:
                    continue
                pair = p.split((v, p.old.replace(v, j, y), p.old.replace(v, j, z)))[1]
                if not self.protected.intersection(pair):
                    pairs.add(pair)
        return tuple(sorted(pairs))

    def openings(self, T, k):
        h = self.live
        for op in T[:k]:
            h = step(h, op)
            assert h
        assert step(h, T[k]) is None and h.issuperset(T[k][0])
        columns = {s.column(x) for x in T[k][1]}
        for a, b in combinations(sorted(h - self.protected - set(T[k][0])), 2):
            for pair, (v,) in s.joins(a, b):
                if columns.isdisjoint(map(s.column, pair)):
                    continue
                u = step(h, (pair, (v,)))
                if not u:
                    continue
                j = k
                while j < len(T) and (r := step(u, T[j])):
                    u = r
                    j += 1
                yield j, pair, v, u

    def dump(self, T, k, pair, v):
        rows = [
            [len(c), *sorted(map(self.code, c))] for c in (self.live, self.protected)
        ]
        rows.append([k, *map(self.code, pair), self.code(v)])
        rows.extend([len(a), *map(self.code, (*a, *b))] for a, b in T)
        return "".join(" ".join(map(str, row)) + "\n" for row in rows + self.factors)

    def decodeorder(self, ops):
        for i, n, a, b, c in ops:
            x, y, z = map(self.decode, (a, b, c))
            yield (
                (i, tuple(sorted((x, y))), (z,))
                if n == 2
                else (i, (x,), tuple(sorted((y, z))))
            )

    def replay(self, T, k, ops, progress=False):
        h = self.live
        debt = Counter()
        peak = len(h)
        takes = []
        gives = []
        w = []
        i = 0
        for d, (j, a, b) in enumerate(ops):
            while i < len(T) and (u := step(h, T[i])):
                h = u
                w.append(T[i])
                i += 1
                peak = max(peak, len(h))
            assert i == j
            if len(a) == 2:
                assert i < len(T) and not self.protected.intersection(a)
                assert set(a).isdisjoint(debt) and set(a).isdisjoint(T[i][0])
                assert (a, b) in s.joins(*a)
                if d:
                    assert not h.issuperset(T[i][0])
                else:
                    assert i == k and not set(map(s.column, a)).isdisjoint(
                        map(s.column, T[k][1])
                    )
                debt[b[0]] += 1
                takes.append(a)
            else:
                (x,) = a
                assert debt[x] > 0 and b in self.returns(x)
                debt[x] -= 1
                if not debt[x]:
                    del debt[x]
                gives.append(b)
            h = step(h, (a, b))
            assert h
            peak = max(peak, len(h))
            w.append((a, b))
        while i < len(T) and (u := step(h, T[i])):
            h = u
            w.append(T[i])
            i += 1
            peak = max(peak, len(h))
        if not progress:
            assert i == len(T) and not debt and len(h) == 31
        return tuple(w), h, peak, Counter(takes) == Counter(gives), i
