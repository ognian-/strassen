"""Fractional private witnesses on every small six-path configuration."""

from itertools import combinations
from math import factorial, lcm

from ._write import emit


def parts(n, k=6, u=1):
    if k == 1:
        if n >= u:
            yield [n]
        return
    for i in range(u, n // k + 1):
        for v in parts(n - i, k - 1, i):
            yield [i, *v]


def kernel(s):
    n = sum(s)
    adjacent = [{i} for i in range(n)]
    for i in range(1, n):
        if i not in [sum(s[:j]) for j in range(1, 6)]:
            adjacent[i - 1].add(i)
            adjacent[i].add(i - 1)
    G = [set(range(n)) - x for x in adjacent]
    weights = {}
    L = 1
    for c, V in enumerate(G):
        edges = [(a, b) for a, b in combinations(sorted(V), 2) if b in G[a]]
        shifts = []
        for a, b in combinations(sorted(V), 2):
            if b in G[a]:
                continue
            B = G[a] & G[b]
            Q = [(i, j) for i, j in edges if i in B and j in B]
            shifts.append((a, b, Q))
        m = lcm(*(2 * len(q) for _, _, q in shifts))
        d = (len(V) - 1) * m
        L = lcm(L, d)
        H = {(a, b): m for a, b in edges}
        for a, b, P in shifts:
            t = m // (2 * len(P))
            for i, j in P:
                H[i, j] -= 2 * t
                for x in [a, b]:
                    for y in [i, j]:
                        H[min(x, y), max(x, y)] += t
        assert min(H.values()) > 0
        assert all(sum(x for e, x in H.items() if z in e) == d for z in V)
        for e, w in H.items():
            weights.setdefault(e, []).append((c, w, d))
    tight = 0
    for pair, values in weights.items():
        w = {i: x * (L // d) for i, x, d in values}
        total = sum(w.values())
        # Test all Hall constraints. Only nonempty common forbidden neighborhoods matter.
        for i in w:
            B = adjacent[i] & w.keys()
            C = sum(w[x] for x in B) + w[i]
            assert C <= total, (s, pair, w, i)
            if C == total:
                tight += 1
            if len(B) == 3:
                u, v = sorted(B - {i})
                assert 2 * (w[i] + w[u]) <= total, (s, pair, w, i)
                assert 2 * (w[i] + w[v]) <= total
            elif len(B) == 2:
                assert 2 * sum(w[x] for x in B) <= total
    return tight


def alpha(r):
    n = sum(r) // 2 + 1
    free = set(range(2 * n - 2))
    E = [
        {i, i + 1}
        for i in range(2 * n - 3)
        if i + 1 not in [sum(r[:j]) for j in range(1, 6)]
    ]

    def cover(s):
        return all(s & e for e in E)

    plans = []
    fees = [0] * 5
    for k in range(n - 4, n + 1):
        for v in combinations(free, k):
            s = set(v)
            if not cover(s) or any(cover(s - {x}) for x in s):
                continue

            def safe(P, s=s):
                return all(not cover((s | set(P)) - {x}) for x in s)

            A = {x for x in free - s if safe([x])}
            costs = []
            for U in combinations(range(n), n - k):
                edges = [a for a in U if a + 1 in U]
                two = edges and edges[-1] - edges[0] >= 2
                cost = (
                    1
                    if not edges
                    else len(A)
                    if not two
                    else len(A) * (len(A) - 1) - 2 * k
                )
                costs.append(cost)
            fees[n - k] += factorial(k) * sum(costs)
            plans.append((v, A))
    return fees, len(plans)


def run():
    data = []
    for n in range(6, 16):
        for s in parts(n):
            t = kernel(s)
            price = alpha([2 * x - 1 for x in s]) if n <= 10 else []
            data.append([s, t, price])
    return data


if __name__ == "__main__":
    emit(run)
