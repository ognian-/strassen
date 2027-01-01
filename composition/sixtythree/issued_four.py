"""The thirteen-purchase decision at 392. All possible mixed four-answers."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..sixtytwo.issued_hints import choices, mixed
from ..sixtytwo.issued_pairs import (
    V,
    complete,
    entries,
    lift,
    read,
    signature,
    sphere,
    xors,
)
from ._write import emit


class Four:
    def __init__(self):
        adj, _, _, _, D, _, _, _, z = sphere()
        self.env = adj, D, z
        W = read("issued_twelve", 61)["prefix"]
        R = self.R = [signature(t, D) for t in W]
        labels = self.labels = {
            i: {
                xors(s & z[i] for j, s in enumerate(R[:8]) if a >> j & 1): a
                for a in range(256)
            }
            for i in V
        }
        assert all(len(L) == 256 for L in labels.values())
        old = {i: [labels[i][y & z[i]] for y in R[8:]] for i in V}
        base = self.base = {i: xors(old[i]) ^ 255 for i in V}
        pairs = self.pairs = {}
        for i, j in combinations(V, 2):
            if j in adj[i]:
                continue
            L = {0}
            for a, b in zip(old[i], old[j], strict=True):
                L |= {t ^ a ^ b for t in L}
            assert len(L) == 16 and base[i] ^ base[j] in L
            pairs[i, j] = L
        self.paths = {}
        self.cost = {}
        self.by = {}
        self.two = {}
        for i in V:
            j = next(j for j in V if j != i and j not in adj[i])
            O = choices(adj, D, z, i, j, 10)
            H = {labels[i][x]: p for x, p in O.items() if not x & z[j]}
            self.paths[i] = H
            c = self.cost[i] = {a: len(p) - 6 for a, p in H.items()}
            L = self.by[i] = sorted(c, key=lambda a: (c[a], a))
            self.two[i] = [[] for _ in range(256)]
            for a, b in combinations(L, 2):
                if c[a] + c[b] <= 4:
                    self.two[i][a ^ b].append((c[a] + c[b], a, b))
            assert sum(x == 0 for x in c.values()) == 28
            for S in self.two[i]:
                S.sort()
        self.mix = {}
        self.records = []
        for name in ("terms", "quotient", "pure"):
            setattr(self, name, cache(getattr(self, name)))

    def load(self, i, j):
        if (i, j) in self.mix:
            return self.mix[i, j]
        adj, D, z = self.env
        roots, V0 = mixed(adj, D, z, i, j)
        out = {
            (self.labels[i][x & z[i]], self.labels[j][x & z[j]]): p
            for x, p in V0.items()
            if len(p) == 10
        }
        self.mix[i, j] = out
        self.records.append([i, j, len(roots), len(out)])
        return out

    def terms(self, i, a, n, e):
        if not n:
            return (((), 0),) if not a else ()
        if not a:
            return ()
        C = self.cost[i]
        if n == 1:
            return (((a,), C[a]),) if C.get(a, 99) <= e else ()
        if n == 2:
            return tuple(((x, y), d) for d, x, y in self.two[i][a] if d <= e)
        out = []
        for u in self.by[i]:
            if C[u] > e:
                break
            for T, d in self.terms(i, a ^ u, n - 1, e - C[u]):
                if (C[u], u) < (C[T[0]], T[0]):
                    out.append(((u, *T), C[u] + d))
        return out

    def quotient(self, i, j, x):
        B = self.pairs[i, j]
        H = B | {t ^ x for t in B}
        C = [-1] * 256
        for k in range(256):
            if C[k] < 0:
                for s in H:
                    C[k ^ s] = k
        return C

    def pure(self, i, j, a, b, e):
        x = a ^ b
        B = self.pairs[i, j]
        if x in B or (a and b and (a in B or b in B)):
            return None
        C = self.quotient(i, j, min(x ^ s for s in B))
        for k in (2, 1, 3, 4, 0):
            if (not a) != (k == 0) or (not b) != (k == 4):
                continue
            for A, w in self.terms(i, a, k, e):
                S = {C[v] for v in A}
                if 0 in S or len(S) != k:
                    continue
                for H, _ in self.terms(j, b, 4 - k, e - w):
                    if 0 not in (T := S | {C[v] for v in H}) and len(T) == 4:
                        return A, H, ()
        return None

    def mixed(self, i, j, a, b):
        B = self.pairs[i, j]
        if a ^ b in B:
            return None
        C = self.quotient(i, j, min(a ^ b ^ s for s in B))
        for x, y in self.load(i, j):
            z = C[x ^ y]
            if not z:
                continue
            for k in (1, 2, 0, 3):
                if (a == x) != (k == 0) or (b == y) != (k == 3):
                    continue
                for A, _ in self.terms(i, a ^ x, k, 0):
                    S = {C[t] for t in A} | {z}
                    if len(S) != k + 1 or 0 in S:
                        continue
                    for H, _ in self.terms(j, b ^ y, 3 - k, 0):
                        T = S | {C[v] for v in H}
                        if len(T) == 4 and 0 not in T:
                            return A, H, (x, y)
        return None

    def witness(self, i, j, r):
        A, H, U = r
        out = [self.paths[i][t] for t in A] + [self.paths[j][t] for t in H]
        if U:
            out.append(self.mix[i, j][U])
        return out


def run():
    s = Four()
    adj, D, z = s.env
    P, words, Z = entries(adj, D, z, s.R, s.labels, s.pairs)
    failed = Counter()
    remain = []
    examples = {}
    idx = Counter()
    for w, B in zip(words, Z, strict=True):
        T = [0] + [s.base[i] ^ B[i] for i in V]

        def need(p, T=T):
            i, j = p
            L = s.pairs[p]
            return bool(T[i] and T[j] and (T[i] in L or T[j] in L))

        Q = sorted(s.pairs, key=need, reverse=True)
        W = lift(adj, P[w[0]], w[1])
        Y = s.R + [signature(W, D)]
        for i, j in Q:
            r = s.pure(i, j, T[i], T[j], 4) or s.mixed(i, j, T[i], T[j])
            if not r:
                failed[i, j] += 1
                idx[need((i, j))] += 1
                break
            kind = bool(r[2])
            if kind not in examples:
                U = s.witness(i, j, r)
                assert complete(
                    [v & (z[i] | z[j]) for v in Y + [signature(u, D) for u in U]], 16
                )
                examples[kind] = [w, i, j, U]
        else:
            remain.append([w, W])
    return {
        "survivors": remain,
        "mixed": sorted(s.records),
        "fails": sorted(failed.items()),
        "kind": sorted(idx.items()),
        "examples": list(examples.values()),
    }


if __name__ == "__main__":
    emit(run)
