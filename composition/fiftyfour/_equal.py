"""Complete acquisitions, exact priced dates and distances in the two geometries."""

from collections import Counter, deque
from functools import cache
from itertools import combinations

from ..fiftythree.versions import relations


def words(n):
    if not n:
        yield ()
        return
    for p in words(n - 1):
        for j in range(max(p, default=-1) + 2):
            yield (*p, j)


def swaps(w):
    for j, k in combinations(range(len(w)), 2):
        if w[j] == w[k]:
            continue
        L = list(w)
        L[j], L[k] = w[k], w[j]
        yield j, k, tuple(L)


def sizes(w):
    return tuple(sorted(Counter(w).values(), reverse=True))


class Library:
    def __init__(self, data):
        t = data[0][1][0][1:]
        assert all(w[1:] == t for K, L in data for w in L)
        self.base, A, B, R = t
        self.pool = tuple(sorted(set(A + B)))
        self.rates = {tuple(S): z for S, z in R}
        assert len(self.rates) == 163 and len(self.pool) == 8
        self.price = cache(self.price)

    def price(self, P, held, tail):
        if not tail:
            return 0, ()

        def pay(q):
            fee = sum(16 + (t.bit_count() + 1) // 2 for t in q)
            gain = self.rates[held]
            a, z = self.price(P, tuple(sorted(held + q)), tail[1:])
            return a + fee - gain, ((held, q, fee, gain), *z)

        return min(
            pay(q) for q in combinations([u for u in P if u not in held], tail[0])
        )

    def evaluate(self, W, blocked=None, proof=False):
        D = [{}, {}]
        Z = [{}, {}]
        labels = sorted(set(W))
        R = {j: tuple(i for i, v in enumerate(W) if v == j) for j in labels}
        live = sorted(j for x in R.values() for j in x[:-1])
        P = {j: tuple(t for t in self.pool if blocked != (j, t)) for j in labels}
        for x in live:
            if x + 1 not in live:
                continue
            for b in [1, 2]:
                for z in [None] + [t for t in live if t not in (x, x + 1)]:
                    a = [0] * len(W)
                    a[x : x + 2] = b, 3 - b
                    if z is not None:
                        a[z] = 1
                    bill = len(W) * self.base
                    trace = [None] * len(W)
                    for j in labels:
                        v, steps = self.price(P[j], (), tuple(a[i] for i in R[j]))
                        bill += v
                        if proof:
                            for i, S in zip(R[j], steps, strict=True):
                                trace[i] = S
                    for k in range(int(z is not None), 2):
                        if bill < D[k].get(x + 1, 10**18):
                            D[k][x + 1] = bill
                            if proof:
                                Z[k][x + 1] = trace
        best = [
            (
                min(q.values()),
                tuple(sorted(j for j, v in q.items() if v == min(q.values()))),
            )
            if q
            else (None, ())
            for q in D
        ]
        return (
            [best, [sorted(S.items()) for S in D], [sorted(S.items()) for S in Z]]
            if proof
            else best
        )


def graph(V, labeled=False):
    # With identical catalogues a path in equality classes lifts to any
    # assignment of names of the prescribed multiplicities at its start.
    lookup = {w if labeled else relations(w): i for i, (w, _, _) in enumerate(V)}

    def nbr(w):
        return sorted({lookup[t if labeled else relations(t)] for j, k, t in swaps(w)})

    return [nbr(w) for w, x, c in V]


def dist(E, i, permitted=None):
    D = [-1] * len(E)
    D[i] = 0
    q = deque([i])
    while q:
        u = q.popleft()
        for v in E[u]:
            if D[v] == -1 and (permitted is None or permitted[v]):
                D[v] = D[u] + 1
                q.append(v)
    return D


def route(w, M, v, E, V, labeled):
    D = dist(E, v)
    R = []
    i = M
    while i != v:
        j = next(j for j in E[i] if D[j] + 1 == D[i])
        z, t, _ = V[j]
        a, b, W = next(
            (a, b, q)
            for a, b, q in swaps(w)
            if (q == z if labeled else relations(q) == t)
        )
        R.append([a, b, W])
        w = W
        i = j
    return R


def scan(V, full=True):
    E = graph(V, not full)
    G = [bool(c[0][1]) for w, t, c in V]
    M = [[sum(1 << j for j in c[k][1]) for w, t, c in V] for k in range(2)]
    stats = [Counter() for _ in range(4)]
    best = {}
    bad = set()
    for i, (w, t, c) in enumerate(V):
        if not G[i]:
            continue
        D = dist(E, i)
        assert min(D) >= 0
        L = dist(E, i, G) if not all(G) else D
        Delta = [(x ^ t).bit_count() for u, x, o in V]
        for a in range(4):
            P = M[a // 2]
            s = P[i]
            if a & 1:
                A = [j for j, z in enumerate(P) if z and not s & z]
            else:
                A = [j for j, z in enumerate(P) if z and s != z]
            if not A:
                stats[a][-1, -1, -1, -1, -1] += 1
                continue
            d = min(Delta[j] for j in A)
            H = [j for j in A if Delta[j] == d]
            h = min(D[j] for j in H)
            live = min((L[j] for j in H if L[j] >= 0), default=-1)
            r = min(D[j] for j in A)
            b = min((Delta[j] for j in A if D[j] == 1), default=-1)
            stats[a][d, b, h, r, live] += 1
            if h >= 2:
                bad.add(i)
            if h >= 2 or d == 0:
                v = min(j for j in H if D[j] == h)
                priority = (a, d == 0, r >= 2)
                key = (d, h, i, v)
                best[priority] = min(best.get(priority, key), key)
    proofs = []
    for (a, zero, hard), (d, h, i, v) in sorted(best.items()):
        r = route(V[i][0], i, v, E, V, not full)
        assert len(r) == h
        proofs.append([a, zero, hard, d, V[i][0], r])
    return {
        "size": [len(V), sum(G), len(bad)],
        "counts": [sorted(z.items()) for z in stats],
        "witness": proofs,
    }
