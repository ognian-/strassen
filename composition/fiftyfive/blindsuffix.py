"""One erased coordinate, two writes, and even a concealed choice of geometry."""

from collections import Counter, defaultdict
from random import Random

from ..fiftyfour._clauses import pack_words
from ..fiftyfour._tuplereads import census, signature
from ..fiftyfour._wirelists import edge_table, names
from ..fortyseven.common import past


def assign(F, k, seed):
    T = sorted(set(map(frozenset, F)), key=lambda x: (-len(x), tuple(sorted(x))))
    V = defaultdict(list)
    for i, row in enumerate(T):
        for x in sorted(row):
            V[x].append(i)
    m = k + 1
    roots = [[i for i in range(m)] for _ in T]
    rng = Random(seed + 55)
    order = sorted(
        V,
        key=lambda x: (
            -max(len(T[j]) for j in V[x]),
            -sum(len(T[j]) for j in V[x]),
            rng.random(),
        ),
    )
    degree = [0] * m
    A = {}
    for idx, x in enumerate(order):
        used = V[x]
        d = sorted(range(m), key=lambda j: (degree[j], rng.random()))

        def take(d=d, used=used):
            for a in range(m):
                u = d[a]
                for v in d[a + 1 :]:
                    if all(roots[j][u] != roots[j][v] for j in used):
                        return u, v

        z = take()
        if not z:
            return idx, None
        u, v = z
        for j in used:
            M = roots[j]
            a, b = M[u], M[v]
            roots[j] = [a if w == b else w for w in M]
        degree[u] += 1
        degree[v] += 1
        A[x] = tuple(sorted((u, v)))
    return len(order), A


def split(F, k, seed):
    T = sorted(set(map(frozenset, F)), key=lambda x: (-len(x), tuple(sorted(x))))
    V = defaultdict(list)
    for i, row in enumerate(T):
        for x in sorted(row):
            V[x].append(i)
    rng = Random(seed + 55)
    order = sorted(
        V,
        key=lambda x: (
            -max(len(T[j]) for j in V[x]),
            -sum(len(T[j]) for j in V[x]),
            rng.random(),
        ),
    )
    load = [0] * len(T)
    rest = list(map(len, T))
    first = set()
    for x in order:
        effect = [
            sum((load[j] + d) ** 2 / (k + 1 - len(T[j])) ** 4 for j in V[x])
            for d in (-1, 1)
        ]
        sign = (
            1
            if effect[1] < effect[0]
            else -1
            if effect[0] < effect[1]
            else rng.choice((-1, 1))
        )
        if sign == 1:
            first.add(x)
        for j in V[x]:
            rest[j] -= 1
            load[j] += sign

    # Local descent on overloaded rows.
    def cost(i, w):
        return max(0, len(T[i]) + abs(w) - k)

    for t in range(50):
        bad = [i for i in range(len(T)) if cost(i, load[i])]
        if not bad:
            return first
        G = T[rng.choice(bad)]

        def debt(x):
            d = -2 if x in first else 2
            return sum(cost(i, load[i] + d) - cost(i, load[i]) for i in V[x])

        x = min(sorted(G), key=lambda x: (debt(x), rng.random()))
        sign = -2 if x in first else 2
        for i in V[x]:
            load[i] += sign
        first.symmetric_difference_update([x])


def cuts(F, A, n):
    # Recover all coefficients. The parity support test is only used
    # to certify that exactly one edge crosses each integral cut.
    G = defaultdict(list)
    incidence = defaultdict(int)
    for i, x in enumerate(F):
        a, b = A[x]
        assert 0 <= a < b < n
        G[a].append((b, i))
        G[b].append((a, i))
        incidence[a] |= 1 << i
        incidence[b] |= 1 << i
    seen = set()
    out = []
    for root in sorted(G):
        if root in seen:
            continue
        parent = {root: (None, None)}
        order = [root]
        for j in order:
            for v, i in G[j]:
                if parent[j][1] == i:
                    continue
                assert v not in parent
                parent[v] = (j, i)
                order.append(v)
        seen.update(order)
        Q = {j: 1 << j for j in order}
        U = {j: incidence[j] for j in order}
        for j in order[:0:-1]:
            v, i = parent[j]
            a, b = A[F[i]]
            assert U[j] == 1 << i
            sign = (Q[j] >> b & 1) - (Q[j] >> a & 1)
            assert sign in (1, -1)
            out.append((i, sign, Q[j], len(order)))
            Q[v] |= Q[j]
            U[v] ^= U[j]
        assert not U[root]
    assert len(out) == len(F)
    return out


def verify(F, A, n):
    stats = Counter()
    for f in F:
        for i, s, Q, m in cuts(f, A, n):
            # Within a tree the erased side determines the answer uniquely.
            # An unrelated loss leaves free choice of the smaller side.
            a = Q.bit_count()
            b = m - a
            stats[a] += b
            stats[b] += a
            stats[min(a, b)] += n - m
    assert sum(stats.values()) == n * sum(map(len, F))
    return [
        max(stats),
        sum(stats.values()),
        sum(i * t for i, t in stats.items()),
        signature(sorted(A.items())),
    ]


def merged(F, k, copies):
    assert copies in (1, 2) and k % copies == 0
    d = k // copies
    if copies == 1:
        banks = [F]
    else:
        S = split(F, k, 0)
        banks = [
            [tuple(x for x in f if (x in S) == choice) for f in F]
            for choice in (True, False)
        ]
    A = {}
    for i, X in enumerate(banks):
        assert max(map(len, X)) == d
        _, U = assign(X, d, 0)
        assert not A.keys() & U.keys()
        t = i * (1 + d)
        A.update({x: (a + t, b + t) for x, (a, b) in U.items()})
    return A


def run(times, inputs):
    _, frames, _ = census()
    standalone = []
    shared = []
    worlds = defaultdict(list)
    for z in past(54, "wirelists")["menus"]:
        b, o, m = z["menu"]
        L = frames[b, o, 0, m]
        F = [f for t, f in L]
        k = max(map(len, F))
        assert k == z["list"]
        if z["colours"] == k:
            N, _, _ = names(L, m)
            A = {x: (0, i) for x, i in N.items()}
        else:
            A = edge_table(L, k, 0)
        w = verify(F, A, k + 1)
        assert w[0] == k
        standalone.append([b, o, m, k, w])
        worlds[m].extend(F)
    for m, F in sorted(worlds.items()):
        k = max(map(len, F))
        for c in (1, 2):
            A = merged(F, k, c)
            w = verify(F, A, k + c)
            assert w[0] == k // c
            # 15-bit suffix, then two 11-bit addresses in little-endian order.
            data = pack_words(
                [x + (a << 15) + (b << 26) for x, (a, b) in sorted(A.items())], 5
            )
            shared.append([m, c, k, len(A), len(F), w, data])
    return {"separate": standalone, "concealed": shared}
