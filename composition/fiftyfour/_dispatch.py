"""Turn equality under all future letters into simultaneous physical requirements."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..fiftythree.dispatch import make, triple
from .common import past

ARMS = (4, 16, 64)
QUOTA = (2, 1, 1)


def legal(parts):
    return all(
        sum(v == t for v, _ in parts) <= k for t, k in zip(ARMS, QUOTA, strict=True)
    )


class Station:
    def __init__(self):
        self.data = {r[1]: r for r in past(32, "fold")["literal"] if r[1] in ARMS}
        self.G = {t: M[3] for t, M in self.data.items()}
        self.H = {t: M[4] for t, M in self.data.items()}
        self.id = {
            t: {x: i for i, g in enumerate(G) for x in g} for t, G in self.G.items()
        }
        self.where = {}
        self.incoming = defaultdict(list)
        for t in ARMS:
            assert sorted(x for g in self.G[t] for x in g) == list(range(512))
            assert all(
                len(g) == 1 or (len(g) == 2 and g[0] ^ g[1] == t) for g in self.G[t]
            )
            for i, row in enumerate(self.H[t]):
                assert len(row) == 9
                for j, q in enumerate(row):
                    if len(self.G[t][q]) == 2:
                        self.where[t, i, j] = (t, q)
                        self.incoming[t, q].append((t, i, j))
        self.parts = sorted(self.incoming)
        assert set(self.parts) == {
            (t, i) for t in ARMS for i, g in enumerate(self.G[t]) if len(g) == 2
        }
        self.nodes = sum(len(G) for G in self.G.values()) + sum(QUOTA)
        self.equality = {}
        self.fail = Counter()
        self.byname = defaultdict(list)
        self.P = Counter()
        for t, u in combinations(ARMS, 2):
            for x in range(512):
                S = self.force(t, u, x)
                if isinstance(S, str):
                    self.fail[S] += 1
                    continue
                self.equality[t, u, x] = S
                self.byname[x].append(S)
                self.P[S] += 1
        for rows in self.byname.values():
            if len(rows) < 3:
                continue
            assert len(rows) == 3
            for i in range(3):
                assert rows[i] <= rows[i - 1] | rows[i - 2]
            self.P[frozenset.union(*rows)] -= 1
        self.P = {S: v for S, v in self.P.items() if v}
        self.terms = [(self.support(S), S, v) for S, v in self.P.items() if S]
        self.base = self.nodes - self.P[frozenset()]
        self.audit = cache(self._audit)

    def support(self, S):
        return frozenset(self.where[r] for r in S)

    def force(self, t, u, x):
        # Paired edges in the two original arms must enter the same singleton.
        # Both pieces of any split have the old outgoing list.
        split = set()
        required = {}
        todo = [x]
        seen = set()
        while todo:
            q = todo.pop()
            if q in seen:
                continue
            seen.add(q)
            a, b = self.id[t][q], self.id[u][q]
            for z, i in ((t, a), (u, b)):
                if len(self.G[z][i]) == 2:
                    split.add((z, i))
            if not legal(split):
                return "split count"
            for j, (r, s) in enumerate(zip(self.H[t][a], self.H[u][b], strict=True)):
                A, B = self.G[t][r], self.G[u][s]
                both = set(A) & set(B)
                if not both:
                    return "different destinations"
                (y,) = both
                todo.append(y)
                for z, i, g in ((t, a, A), (u, b, B)):
                    if len(g) == 2:
                        v = g.index(y)
                        if required.setdefault((z, i, j), v) != v:
                            return "inconsistent"
        assert set(required.values()) <= {1}
        assert self.support(required) == split
        return frozenset(required)

    def active(self, K):
        return frozenset(r for q in K for r in self.incoming[q])

    def cost(self, Y):
        return self.base - sum(v for _, S, v in self.terms if S <= Y)

    def harm(self, K, Y):
        """Increase from flipping each live redirect, with zero padding for no error."""
        n = self.cost(Y)
        return sorted(
            ((self.cost(Y ^ {r}) - n, r) for r in self.active(K)), reverse=True
        )

    def _audit(self, K, Y):
        assert len(K) == 4 and legal(K) and self.support(Y) <= K
        X = make(self.data, sorted(K), sorted(Y))
        n, L, _ = triple(X)
        assert n == self.cost(Y)
        # Compare *every* cross-arm pair, not just the state count.
        ids = {
            t: {x: i for i, g in enumerate(G) if len(g) == 1 for x in g}
            for _, t, _, G, H, _ in X
        }
        for t, u in combinations(ARMS, 2):
            for x in range(512):
                eq = x in ids[t] and x in ids[u] and L[t, ids[t][x]] == L[u, ids[u][x]]
                v = self.equality.get((t, u, x))
                assert eq == (v is not None and v <= Y)
        return n
