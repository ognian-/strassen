"""One bit before the thirteenth purchase. Exact revealed remainders."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, pairwise

from ..sixty.glue import combine_paths, link_paths
from ..sixtyone.issued_spare import basis, least
from ..sixtyone.issued_walks import bridges
from ._write import emit
from .issued_pairs import complete, lift, read, signature, sphere, xors


def menu(info=False):
    adj, _, _, _, D, _, _, _, z = sphere()
    W = read("issued_twelve", 61)["prefix"]
    V = read("issued_extra", 61)["nonempty"]
    candidates = [(h, m) for h, row in enumerate(V) for m in row[2]]
    walks = [lift(adj, V[h][0], m) for h, m in candidates]
    H = [{signature(t, D) & u: t for t in link_paths(adj, i)} for i, u in enumerate(z)]
    R = [signature(t, D) for t in W]
    A = [signature(t, D) for t in walks]

    @cache
    def answers(i, t, k):
        if not k:
            return [()] if not t else []
        if not t:
            return []
        out = []
        for S in combinations(sorted(H[i]), k - 1):
            u = xors(S) ^ t
            if u in H[i] and (not S or u > S[-1]):
                out.append((*S, u))
        return out

    def far(i, j, Y):
        t = xors(Y)
        for k in (2, 1, 3, 0, 4):
            for U in answers(i, t & z[i], k):
                for L in answers(j, t & z[j], 4 - k):
                    if complete(Y + list(U + L), 16):
                        return [H[i][s] for s in U] + [H[j][s] for s in L]
        return None

    if info:
        return far, (adj, D, z, R, A)
    F = {}
    for i, j in combinations(range(1, 15), 2):
        if j in adj[i]:
            continue
        X = z[i] | z[j]
        Y = [t & X for t in R]
        F[i, j] = [far(i, j, Y + [t & X]) for t in A]
    return candidates, walks, F, (adj, D, z, R, A)


def cover(F):
    S = [
        sum((1 << t) for t, row in enumerate(F.values()) if row[i])
        for i in range(len(next(iter(F.values()))))
    ]
    for n in range(1, len(S) + 1):
        good = [
            A
            for A in combinations(range(len(S)), n)
            if all(any((S[j] >> i) & 1 for j in A) for i in range(len(F)))
        ]
        if good:
            return [x.bit_count() for x in S], good
    return S, []


def choices(adj, D, z, i, j, limit=10):
    near = j in adj[i]
    out = {}
    X = z[i] | z[j]

    def include(t):
        a = signature(t, D) & X
        if a and (a not in out or len(out[a]) > len(t)):
            out[a] = list(t)

    for a, b in ((i, j), (j, i)):
        alive = adj[a] - {b}
        edges = {u: sorted(adj[u] & alive) for u in alive}

        def recurse(T, edges=edges):
            h = T[-1]
            if len(T) >= 6 and T[0] in edges[h] and T[1] < T[-1]:
                include(T)
            if len(T) < limit:
                for v in edges[h]:
                    if v > T[0] and v not in T:
                        recurse(T + [v])

        for v in sorted(alive):
            recurse([v])
    if near:
        for t in bridges(adj, i, j):
            include(t)
    elif limit >= 10:
        common = adj[i] & adj[j]
        for a in link_paths(adj, i):
            if common.issubset(a):
                for b in link_paths(adj, j):
                    if common.issubset(b) and (c := combine_paths(adj, a, b)):
                        include(c)
    return dict(sorted(out.items(), key=lambda r: len(r[1])))


def priced(Y, n, U, bound):
    r = len(basis(Y))
    if r < n - 3:
        return None
    K = basis(t for i, t in enumerate(Y) if len(basis(Y[:i] + Y[i + 1 :])) == r)
    goal = least(xors(Y), K)
    T = basis(Y)
    A = [(x, len(t), least(x, K), least(x, T)) for x, t in U.items()]
    if n - r == 3:
        A = [v for v in A if v[-1]]
    groups = defaultdict(list)
    for q in range(max(n - r + 1, 2), 5):
        groups.clear()
        if q == 2:
            groups[0].append((0, ()))
        elif q == 3:
            for x, a, u, v in A:
                if a + 12 > bound:
                    break
                groups[u].append((a, (x,)))
        for (x, a, u, v), (y, b, s, t) in combinations(A, 2):
            if a + b + 6 * (q - 2) > bound or n - r == 3 and v == t:
                continue
            if q == 4:
                groups[u ^ s].append((a + b, (x, y)))
            for c, Z in groups.get(goal ^ u ^ s, ()):
                if (
                    a + b + c <= bound
                    and len({*Z, x, y}) == q
                    and complete([*Y, *Z, x, y], n)
                ):
                    return [U[k] for k in (*Z, x, y)]
    return None


def retract(adj, D, z):
    def val(a, b):
        return 0 if a == b else D[min(a, b), max(a, b)]

    records = []
    for i in range(15):
        dist = {i: 0}
        queue = [i]
        C = {}
        for t in queue:
            for v in adj[t]:
                if v not in dist:
                    dist[v] = dist[t] + 1
                    queue.append(v)
            if t != i:
                C[t] = (
                    {t}
                    if t in adj[i]
                    else set.union(*(C[v] for v in adj[t] if dist[v] < dist[t]))
                )
        F = {t: min(r) for t, r in C.items()}
        root = min(adj[i])
        order = [root]
        h = {root: 0}
        for a in order:
            for b in sorted(adj[a] - {i}):
                assert F[b] == F[a] or F[b] in adj[F[a]]
                s = h[a] ^ ((val(a, b) ^ val(F[a], F[b])) & z[i])
                if b not in h:
                    order.append(b)
                assert h.setdefault(b, s) == s
        assert len(h) == 112
        records.append(
            [
                i,
                sorted(Counter(map(len, C.values())).items()),
                sum(bool(s) for s in h.values()),
            ]
        )
    bip = {}
    for root in range(15, len(adj)):
        if root in bip:
            continue
        bip[root] = 0
        order = [root]
        for a in order:
            for b in adj[a] - set(range(15)):
                if b not in bip:
                    order.append(b)
                assert bip.setdefault(b, 1 - bip[a]) != bip[a]
    return records, sorted(Counter(bip.values()).items())


def mixed(adj, D, z, i, j):
    X = z[i] | z[j]
    G = {
        a: [(b, D[min(a, b), max(a, b)] & X) for b in sorted(B - {i, j})]
        for a, B in enumerate(adj)
        if a not in {i, j}
    }
    roots = [a for a in G if any(b > a and c & z[i] for b, c in G[a])]
    costs = {}
    for r in roots:
        Q = [(r, 0, 0)]
        seen = defaultdict(dict)
        seen[r][0] = [r]
        for a, t, d in Q:
            if d == 5:
                break
            for b, c in G[a]:
                if (y := t ^ c) not in seen[b]:
                    seen[b][y] = seen[a][t] + [b]
                    Q.append((b, y, d + 1))
        for a, t, d in Q:
            for b, c in [(a, 0), *G[a]]:
                if b < a:
                    continue
                for u, path in seen[b].items():
                    x = u ^ t ^ c
                    if x & z[i] and x & z[j]:
                        m = len(path) - 1 + d + (b != a)
                        if x not in costs or len(costs[x]) > m:
                            W = seen[a][t] + path[-1 - (a == b) : 0 : -1]
                            if b == r and a != b:
                                W = seen[a][t]
                            assert len(W) == m and signature(W, D) & X == x
                            costs[x] = W
    return roots, costs


def run():
    cand, w, F, (adj, D, z, R, _A) = menu()
    misses = [p for p, t in F.items() if not any(t)]
    chosen = [
        w[3],
        w[11],
        lift(adj, [1, 8, 2, 11, 4, 12, 7, 13, 2, 8, 3, 14, 6, 10], 5177),
    ]
    costs = Counter()
    far, _ = menu(True)
    fixed = read("issued_twelve", 61)["prefix"]
    future = read("issued_final", 61)["result"]["improved"]["paths"]
    assert future[:12] == fixed and sum(map(len, future)) == 656
    prefixes = [sum(map(len, future[:k])) for k in range(18)]

    def valid(W, i, j):
        for T in W:
            assert len(T) > 0 and not set(T) & {i, j}
            assert all(y in adj[x] for x, y in pairwise([*T, T[0]]))
        return [signature(t, D) & (z[i] | z[j]) for t in W]

    table = []
    forced = {}
    proof = []
    exchange = []
    for i, j in combinations(range(15), 2):
        n = 14 if i in adj[j] else 16
        assert complete(valid(future, i, j), n)
        X = z[i] | z[j]
        Y = [t & X for t in R]
        U = choices(adj, D, z, i, j, 8) if n == 14 else {}
        tails = []
        for k, path in enumerate(chosen):
            assert min(path) >= 15 and len(path) == 28
            P = Y + valid([path], i, j)
            if n == 16:
                t = far(i, j, P)
            else:
                t = priced(P, n, U, 24)
            if t is not None:
                assert complete(P + valid(t, i, j), n)
            tails.append(t)
        if n == 16 and sum(t is not None for t in tails) == 1:
            k = next(k for k, t in enumerate(tails) if t)
            forced.setdefault(str(k), [i, j])
        if n == 16 and all(tails) and len(set(valid(chosen, i, j))) == 3:
            exchange.append([i, j])
        extra = {}
        if (i, j) in ((5, 12), (1, 6)):
            x = 0 if i == 5 else 1
            roots, extra = mixed(adj, D, z, i, j)
            U0 = choices(adj, D, z, i, j, 10) | extra
            trial = dict(sorted(U0.items(), key=lambda X: len(X[1])))
            assert not priced(Y + valid([chosen[x]], i, j), 16, trial, 28)
            proof.append(
                [i, j, x, roots, sorted(Counter(map(len, extra.values())).items())]
            )
        if (i, j) == (1, 3):
            assert len(basis(Y + valid([chosen[2]], i, j))) < 13
        for k, budget in enumerate((29, 26, 24)):
            if any(t and sum(map(len, t)) <= budget for t in tails[: k + 1]):
                continue
            for l in range(k + 1):
                V = choices(adj, D, z, i, j, 10 if budget >= 28 else 8)
                P = Y + valid([chosen[l]], i, j)
                t = priced(P, n, V, min(28, budget))
                if not t and budget > 28:
                    t = priced(P, n, trial, budget) if (i, j) == (5, 12) else None
                if t:
                    assert len(t) <= 4 and complete(P + valid(t, i, j), n)
                    tails[l] = t
                    break
            else:
                raise AssertionError((i, j, k))
        for k in range(3):
            costs[k, min(sum(map(len, t)) for t in tails[: k + 1] if t)] += 1
        table.append([i, j, tails])
    return {
        "proof": proof,
        "exchange": exchange,
        "projection": retract(adj, D, z),
        "misses": misses,
        "first": cand,
        "chosen": chosen,
        "costs": sorted(costs.items()),
        "rows": table,
        "forced": forced,
        "prefixes": prefixes,
    }


if __name__ == "__main__":
    emit(run)
