"""Exact left-vertex order formula on simple cubic instances of the 57m family."""

from collections import defaultdict, deque
from functools import cache

from ..fiftythree._loads import indices, packed
from ..fiftythree.barriers import loads
from ..fiftythree.lineage import build, check
from ._vertex import local, ports
from .blockorder import left

F = (0, 1, 2, 2, 2, 2, 1, 0)


def adj(E):
    G = ports(E)[1]
    assert len(set(map(tuple, E))) == len(E) and all(len(q) == 3 for q in G.values())
    return [
        [[E[e][1 - s] for e in G[s, i]] for i in sorted(v[1] for v in G if v[0] == s)]
        for s in (0, 1)
    ]


def normalize(E):
    U, V = [{j: i for i, j in enumerate(sorted({q[s] for q in E}))} for s in (0, 1)]
    return [(U[x], V[y]) for x, y in E]


class Table:
    def __init__(self, L, R):
        self.L, self.R = L, R
        self.n = len(L)
        self.full = (1 << len(L)) - 1
        self.live = []
        self.rows = []
        for U in R:
            m = sum(1 << j for j in U)
            self.rows.append(
                (m, {sum(1 << U[k] for k in indices(i)): F[i] for i in range(8)})
            )
        for x in range(1 << len(L)):
            self.live.append(sum(q[m & x] for m, q in self.rows))
        self.priv = [sum(1 << r for r in U if R[r][0] != j) for j, U in enumerate(L)]

    def delta(self, x, j):
        return tuple(
            v[(x | 1 << j) & m] - v[x & m] for r in self.L[j] for m, v in [self.rows[r]]
        )

    def row(self, x, j, a):
        # a is the first noncentral (private) port on this left vertex.
        D = self.delta(x, j)
        order = (0, a, 3 - a) if D[0] < 0 else (a, 3 - a, 0)
        return 18 + self.live[x] + min(0, D[0]) + D[a], order

    def stop(self, u, a, v, b):
        # Exempt the first private at u and the last private at v.
        return (
            self.priv[u]
            & self.priv[v]
            & ~(1 << self.L[u][a])
            & ~(1 << self.L[v][3 - b])
        )

    def decide(self, h, contacts):
        # State x is between two consecutive groups and under h-16.
        # A more crowded boundary can only occur in isolation.
        seen = {0: ()}
        todo = [0]
        for x in todo:
            if x == self.full:
                break
            for u in indices(self.full ^ x):
                y = x | 1 << u
                if y in seen:
                    continue
                for a in (1, 2):
                    if self.row(x, u, a)[0] > h:
                        continue
                    if not contacts or self.live[y] + 16 <= h:
                        seen[y] = (*seen[x], (u, a))
                        todo.append(y)
                        break
                    for v in indices(self.full ^ y):
                        z = y | 1 << v
                        if z in seen:
                            continue
                        for b in (1, 2):
                            if self.row(y, v, b)[0] <= h and not self.stop(u, a, v, b):
                                assert self.live[z] + 16 <= h
                                seen[z] = (*seen[x], (u, a), (v, b))
                                todo.append(z)
                                break
        return len(seen), seen.get(self.full)

    def price(self, path):
        cuts = []
        x = 0
        assert sorted(u for u, a in path) == list(range(self.n))
        for k, (u, a) in enumerate(path):
            h, O = self.row(x, u, a)
            r = self.live[x]
            stop = self.stop(*path[k - 1], u, a) if k else 0
            cuts.append([x, r, u, O, h, stop])
            x |= 1 << u
        lower = max(t[4] for t in cuts)
        bill = max([lower] + [16 + r for _, r, u, o, h, s in cuts if s])
        return lower, bill, cuts

    def optimum(self):
        tests = []
        out = []
        h = 18
        for enforce in (False, True):
            while True:
                n, path = self.decide(h, enforce)
                tests.append([int(enforce), h, n])
                if path:
                    a, b, cuts = self.price(path)
                    assert (b if enforce else a) == h
                    out.append([h, path, cuts])
                    break
                h += 1
        return [*out, tests]


@cache
def recipe(O):
    base = left(3, False)
    B, M = local(0, 3)
    assert [t for t in base if t in M] == list(M[1:] + M[:1])
    flip = O[-1] != 0
    P = O[::-1] if flip else O

    def perm(t):
        return (
            (t & 4095)
            | ((t >> 12 & 4095) << (12 * P[0]))
            | ((t >> 24 & 4095) << (12 * P[1]))
        )

    L = tuple(map(perm, base))
    if flip:
        L = L[::-1]
    assert sorted(L) == sorted(B + M)
    i, j, k = [L.index(M[r]) for r in O]
    z = list(loads(L))
    heights = [
        max(y) for y in (z[: i + 1], z[i + 1 : j + 1], z[j + 1 : k + 1], z[k + 1 :])
    ]
    assert heights == ([0, 16, 18, 10] if flip else [10, 18, 16, 0])
    return L


def assignments(L, R, h, cuts):
    rank = {u: i for i, (_, _, u, *_) in enumerate(cuts)}
    groups = [[] for _ in range(len(L) + 1)]
    for r, Y in enumerate(R):
        i, j = sorted(rank[t] for t in Y[1:])
        t = next((k for k in range(i + 1, j + 1) if cuts[k][1] <= h - 16), None)
        if t is None:
            assert j == i + 1
            if L[cuts[i][2]][cuts[i][3][0]] == r:
                t = i
            else:
                assert L[cuts[j][2]][cuts[j][3][-1]] == r
                t = j + 1
        assert t == len(L) or cuts[t][1] <= h - 16
        p = sum((rank[v] < t) << k for k, v in enumerate(Y))
        # Late service for the preceding block, ordinary preparation, then early.
        groups[t].append((0 if p >= 6 else 2 if p < 2 else 1, r, p))
    for g in groups:
        assert all(sum(a == b for a, r, p in g) <= 1 for b in [0, 2])
    return [sorted(g) for g in groups]


def realize(E, h, cuts, orders):
    L, R = adj(E)
    G = ports(E)[1]
    n = len(E)
    T, M, _V = build(E)
    for k in (0, 1):
        assert build(E, k)[0] == T
    pool = defaultdict(deque)
    for i, (_, _, z) in enumerate(T):
        pool[packed(z, 2 * n)].append(i)
    jobs = assignments(L, R, h, cuts)
    schedule = []
    track = []

    def issue(s, v, Q):
        I = G[s, v]
        B, K = local(s, 3)
        assert sorted(Q) == sorted(B if s else B + K)
        for t in Q:
            if not s and t in K:
                e = I[K.index(t)]
                z = packed(M[e], 2 * n)
            else:
                z = sum(
                    (t >> (j * 12) & 4095) << (12 * (2 * e + s))
                    for j, e in enumerate(I)
                )
            schedule.append(pool[z].popleft())

    for i, g in enumerate(jobs):
        for placement, v, p in g:
            track.append([len(schedule), 1, v, p, placement])
            issue(1, v, [local(1, 3)[0][j] for j in orders[p][1]])
        if i < len(cuts):
            _, _, u, O, _, _ = cuts[i]
            track.append([len(schedule), 0, u, O])
            issue(0, u, recipe(tuple(O)))
    assert sorted(schedule) == list(range(n * 57))
    sorted_terms = tuple(T[j] for j in schedule)
    check((8 * n, 2, 3), sorted_terms)
    curve = list(loads([t[2] for t in sorted_terms]))
    assert max(curve) == h
    return {"preparations": jobs, "blocks": track, "order": schedule, "loads": curve}
