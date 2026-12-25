"""Common masks for count channels. Prefix prices across every damaged pair."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftytwo.witness import build, domain


def charts(game):
    states, w, cap, q, goals = game
    assert w == 1024

    @cache
    def allowed(v, k):
        return (
            not v
            or k > 0
            and any(allowed(v & ~g, k - 1) for g in goals if g & (v & -v))
        )

    live = [(1 << j, t) for j, t in enumerate(states) if q >> j & 1]
    obs = []
    for u in range(w):
        R = {}
        for h, x in live:
            k = (u & x).bit_count()
            R[k] = R.get(k, 0) | h
        obs.append(tuple(R.values()))

    def accepts(u, v):
        return all(allowed(a & b, cap) for a in obs[u] for b in obs[v])

    return accepts


def reply(u, v, joint):
    a, b, d = u.bit_count(), v.bit_count(), (u & v).bit_count()
    if not joint:
        return a.bit_length() + b.bit_length()
    return ((a + 1) * (b + 1) - d * (d + 1) - 1).bit_length()


def build_tables():
    G = build()
    keys = sorted(G)
    accept = [charts(G[i]) for i in keys]
    E = list(combinations(range(len(keys)), 2))

    @cache
    def pack(g):
        return sum(1 << k for k, (i, j) in enumerate(E) if g >> i & 1 and g >> j & 1)

    info = {}
    for u, v in combinations(range(1024), 2):
        stock = u | v
        if domain(stock) == 31:
            continue
        g = sum(1 << j for j, f in enumerate(accept) if f(u, v))
        if g.bit_count() > 1:
            info[u, v] = pack(g)
    return keys, [(keys[i], keys[j]) for i, j in E], info


def optimize(E, allbits):
    @cache
    def mass(M):
        if not M:
            return 0
        return min((1 << b) + mass(M & ~m) for m, b, u, v in E if m & M & -M)

    @cache
    def total(M, cap, w):
        if not M:
            return (0, ())
        if mass(M) > cap:
            return (10**9, ())
        best = (10**9, ())
        for m, b, u, v in E:
            if not m & M:
                continue
            R = M & ~m
            if mass(R) + (1 << b) > cap:
                continue
            for k in range(w - b + 1):
                space = 1 << (w - k)
                if mass(R) + space > cap:
                    continue
                a, S = total(R, cap - space, w)
                best = min(
                    best,
                    (
                        a + (b + k) * (m & M).bit_count(),
                        ((u, v, k, b, (m & M).bit_count()), *S),
                    ),
                )
        return best

    @cache
    def solve(w):
        a, S = total(allbits, 1 << w, w)
        assert a < 10**9
        return a, S

    return (mass(allbits) - 1).bit_length(), solve


def available(B, T, full):
    menus = [{}, {}]
    single = full
    shared = [0] * 32
    dup = [0] * 32
    for (u, v), m in T.items():
        if (u | v) & ~B:
            continue
        if not u:
            single &= ~m
        shared[domain(u) & domain(v)] |= m
        dup[domain(u & v)] |= m
        for j, D in enumerate(menus):
            t = reply(u, v, j)
            if m not in D or t < D[m][0]:
                D[m] = (t, u, v)

    def unique(U):
        out = []
        bad = full ^ U[0]
        while bad:
            i = bad & -bad
            sub = []
            for j, m in enumerate(U):
                if m & i and not any((j & k) == k for k in sub):
                    sub.append(j)
            assert sub
            out.append([i.bit_length() - 1, sub])
            bad ^= i
        return out

    def prune(D):
        return sorted(
            (m, *p)
            for m, p in D.items()
            if not any(n != m and m & ~n == 0 and z[0] <= p[0] for n, z in D.items())
        )

    return list(map(prune, menus)), [single.bit_count(), unique(shared), unique(dup)]


def run_cases(data):
    from ..fiftytwo.protocols import codes

    _K, E, T = data
    full = (1 << len(E)) - 1
    possible = [0] * 1024
    for (u, v), a in T.items():
        possible[u | v] |= a
    for j in range(10):
        for i in range(1024):
            if i >> j & 1:
                possible[i] |= possible[i ^ (1 << j)]

    def survive(X):
        return tuple(X & ~(3 << (2 * k)) for k in range(5))

    stocks = [X for X in range(1024) if all(possible[B] == full for B in survive(X))]
    live = sorted({B for X in stocks for B in survive(X)})
    tables = {i: available(i, T, full) for i in live}
    options = {}
    info = {}
    for i, (two, stats) in tables.items():
        details = []
        for j, R in enumerate(two):
            costs = [min(b for m, b, u, v in R if m >> k & 1) for k in range(len(E))]
            s, f = optimize(tuple(R), full)
            options[i, j] = s, f
            details.append([len(R), Counter(costs), s, f(s)])
        info[i] = [stats, details]
    result = []
    C = codes(5)
    for X in stocks:
        for j in (0, 1):
            L = survive(X)
            p = [options[B, j] for B in L]
            limit = min(max(k + s for k, (s, f) in zip(code, p)) for code in C)
            choices = []
            for code in C:
                if max(k + s for k, (s, f) in zip(code, p)) > limit:
                    continue
                per = [f(limit - k) for k, (s, f) in zip(code, p)]
                cost = sum(k * len(E) + a for k, (a, S) in zip(code, per))
                choices.append((cost, code, per))
            best = min(choices)

            # Direct protocols send two raw masks, or a fixed-length
            # index of two distinct submasks of the surviving stock.
            def direct(raw, L=L, j=j):
                out = []
                for B in L:
                    code = (
                        20
                        if raw
                        else (1 << B.bit_count()) * ((1 << B.bit_count()) - 1) // 2
                    )
                    bits = (code - 1).bit_length() if not raw else 20
                    out.extend(
                        [
                            3
                            + bits
                            + min(b for m, b, u, v in tables[B][0][j] if m >> k & 1)
                            for k in range(len(E))
                        ]
                    )
                return max(out), sum(out)

            # Fixed three-bit erasure word plus a menu optimized at the common cap.
            cap = max(s for s, f in p)
            fixed = (3 + cap, 3 * len(L) * len(E) + sum(f(cap)[0] for s, f in p))
            result.append([X, j, direct(True), direct(False), fixed, limit, best])
    return {
        "pairs": E,
        "queries": len(T),
        "states": len(set(T.values())),
        "menus": info,
        "prices": result,
    }


def run(times, inputs):
    return run_cases(build_tables())
