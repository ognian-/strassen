"""Borrow a third date to connect disconnected endpoints."""

from functools import cache
from itertools import combinations

from ._dates import Book, kind, shortest
from ._swap import locations, replay


class Routes(Book):
    def __init__(self, P, F):
        super().__init__(P, F)
        self.own = S = locations(self)
        self.helpers = {
            k: [i for i in dict.fromkeys([60, 65, *range(83)]) if not S[i] & ~k]
            for k in self.unused
        }

        @cache
        def pool(q):
            return {k for k in self.unused if q & k}

        self.pool = pool

    def final(self, i, j, e):
        u, v = e
        a = self.P[j] if u == -2 else self.unused[u][0]
        b = self.P[i] if v == -1 else self.unused[v][int(v == u)]
        assert a != b
        return a, b

    def move(self, i, j, e):
        a, b = self.final(i, j, e)
        if b not in self.P:
            i, j, a, b = j, i, b, a
        assert b == self.P[i]
        return i, j, a, b

    def direct(self, i, j, e):
        a, b = self.final(i, j, e)
        P, S, H = self.P, self.own, self.H
        for g, h, x, y in [(i, j, a, b), (j, i, b, a)]:
            if x == P[h]:
                continue
            for z in self.supply(S[g] & ~H[x]):
                v = next((v for v in self.unused[z] if v not in (x, y)), None)
                if v is None:
                    continue
                for l in self.helpers[z]:
                    if l in (i, j):
                        continue
                    path = [(l, v), (g, x), (h, y), (l, P[l])]
                    if replay(self, path):
                        return path

    def hard(self):
        for i, j in combinations(range(83), 2):
            T = self.table(i, j)
            D, _ = shortest(T)
            for e, (m, b, free, t) in T.items():
                if e in D or kind(*e) == 2:
                    continue
                yield i, j, e, m

    def search(self, i, j, e, extra=(60, 65), abstract=None, restricted=False):
        P, H = self.P, self.H
        a, b = self.final(i, j, e)
        if abstract is None:
            X = tuple(dict.fromkeys((i, j, *extra)))
        else:
            X = (i, j) + (-1,) * abstract
        if restricted:
            abstract = 0
        base = tuple(P[x] if x >= 0 else 0 for x in X)
        calendar = base + tuple(x for x in (a, b) if x not in P)
        target = tuple(calendar.index(x) for x in (a, b)) + tuple(range(2, len(X)))
        ending = tuple(x if x >= 81 and abstract is None else 0 for x in X)
        fixed = 0
        for t, x in enumerate(P):
            if t not in X and (abstract is not None or t < 81):
                fixed |= H[x]
        A = self.initial & ~fixed
        last = [
            H[x] if t not in X and abstract is None else 0
            for t, x in enumerate(P[81:], 81)
        ]
        if abstract is None and (i >= 81 or j >= 81):
            A |= (H[a] | H[b]) & ~fixed
        # Early changes can improve the tail by front-loading owners
        # already required. Avoid auxiliary early reads of irrelevant bits.
        order = {}

        def code(mask):
            q = mask & A
            r = 0
            while q:
                bit = q & -q
                q -= bit
                r |= order.setdefault(bit, 1 << len(order))
            return r

        M = [code(H.get(v, 0)) for v in calendar]
        late = tuple(map(code, last))
        mandatory = code(self.initial)
        # When a fresh address itself occupies a late position, a
        # previously unseen owner could break a deadline. Replay the full
        # trace on actual identity masks before accepting an upper bound.
        pool = {}
        for m, vs in self.unused.items():
            n = code(m)
            if not n and abstract is None:
                continue
            for v in vs:
                if v not in calendar:
                    pool.setdefault(n, []).append(v)
        raw = tuple(
            k for k in sorted(pool) if not any(k != n and not k & ~n for n in pool)
        )
        options = calendar + tuple(pool[t][0] for t in raw)
        path = short(
            tuple(M), target, ending, late, mandatory, raw, abstract is not None
        )
        if path is None or abstract is not None:
            return path
        plan = [(X[k], options[t]) for k, t in path]
        if replay(self, plan):
            return plan


@cache
def short(M, target, ending, late, mandatory, raw, abstract):
    from collections import deque

    initial = tuple(range(len(ending)))
    V = M + raw

    def allowed(q):
        served = 0
        special = list(late)
        for tag, i in zip(ending, q, strict=True):
            if tag:
                special[tag - 81] = V[i]
            else:
                served |= V[i]
        for j, h in enumerate(special):
            if (h & ~served).bit_count() > 2 - j:
                return False
            served |= h
        return not mandatory & ~served

    Q = deque([initial])
    prev = {initial: None}
    used = set()
    while Q:
        s = Q.popleft()
        if s == target:
            path = []
            while s != initial:
                b, j, t = prev[s]
                path.append((j, t))
                s = b
            return tuple(reversed(path))
        for j in range(len(s)):
            fixed = s[:j] + s[j + 1 :]
            if (j, fixed) in used:
                continue
            used.add((j, fixed))
            for t in range(len(V)):
                if t in s and (not abstract or t < len(M)):
                    continue
                q = s[:j] + (t,) + s[j + 1 :]
                if q not in prev and allowed(q):
                    prev[q] = s, j, t
                    Q.append(q)
