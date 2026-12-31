"""Simultaneous recourse, forced designation, and two marked banks."""

import json
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path


def old(k, p):
    return json.loads(
        (
            Path(__file__).resolve().parents[2]
            / "artifacts"
            / f"campaign{k}"
            / (p + ".json")
        ).read_text()
    )


def recourse(T, x, y, d, e):
    choices = {}
    R = range(len(T))

    def edges(h):
        return [
            [
                (j, w)
                for j in R
                if (w := sum(a != b for a, b in zip(u[:h], T[j][:h]))) <= 1
            ]
            for u in T
        ]

    D, E = edges(d), edges(e)
    for i in R:
        # X stays, delayed Y, early Y and Y reverting to X.
        for (j, a), (k, b) in product(D[i], E[i]):
            for h, c in E[j]:
                f = [x[i], -1, -1]
                for u, z in ((a, y[j]), (b, y[k]), (a + c, x[h])):
                    f[u] = max(f[u], z)
                choices.setdefault(tuple(f), (i, j, k, h))

    def dominates(g, f):
        # It suffices to discard coefficients dominated at the same or higher slopes.
        return all(max(g[i:]) <= max(f[i:]) for i in range(3)) and any(
            max(g[i:]) < max(f[i:]) for i in range(3)
        )

    return [
        (v, choices[v]) for v in choices if not any(dominates(u, v) for u in choices)
    ]


def forced(T, x, y, d, e):
    # Late address chosen separately on either change into the second date.
    def diffs(i, j, h):
        return sum(1 << l for l in range(h) if T[i][l] != T[j][l])

    F = []
    for i in range(len(T)):
        for j in range(len(T)):
            if diffs(i, j, d).bit_count() > 1:
                continue
            R = [x[i], y[j]]
            for a, U in ((i, y), (j, x)):
                R.extend(
                    min(
                        (z for k, z in enumerate(U) if diffs(a, k, e) == 1 << b),
                        default=10**9,
                    )
                    for b in range(e)
                )
            F.append(max(R))
    return min(F) if min(F) < 10**9 else None


def _regret(group, price, sets, n):
    costs = [
        min(
            max(v[t] for t in group) + price * (len(S) > 1)
            for k, S, v, _ in sets
            if k == i
        )
        for i in range(n)
    ]
    best = min(costs)
    return [z - best for z in costs]


def sales():
    cases = old(56, "sharednodes")
    oldmenu = old(58, "calibrations_decisions")
    profiles = {}
    counts = Counter()
    for r, w in enumerate(cases["walks"][:26]):
        T = [t[3] for t in w["traces"]]
        for l, c in enumerate(oldmenu["charges"]):
            for a in range(2):
                U = [_regret(B[a], c, w["sets"], len(T)) for B in cases["groups"][1:3]]
                for d, e in ((1, 3), (2, 4), (3, 4), (4, 5)):
                    if e > min(map(len, T)):
                        continue
                    for rev, (x, y) in enumerate((U, U[::-1])):
                        S = recourse(T, x, y, d, e)
                        H = forced(T, x, y, d, e)
                        p = oldmenu["dated"][r][l][a][e - 1]
                        s = tuple(sorted({f for f, witness in S}))
                        key = (d, e, p[0], tuple(tuple(v) for v in p[1 + rev]), s, H)
                        counts[key] += 1
                        if key not in profiles:
                            profiles[key] = [r, c, a, rev, S]
    return [[*k, counts[k], v] for k, v in profiles.items()]


def budgets():
    # Keep positional spelling and all minimum bills of the archived hardware.
    bank = old(57, "wirecycle")
    G = [
        [
            (m, m ^ (1 << j), 0, 1, r)
            for m, d, r, _ in bank["records"]
            if d == 6
            for j in range(14, 39)
            if m >> j & 1
        ]
    ]
    G += [r["portfolio"] for r in old(57, "wirebills") if r["portfolio"]]
    limited = [[u for u in g if u[2] == 0] for g in G]
    cheap = [[u for u in g if u[3:] == min(z[3:] for z in g)] for g in limited]
    return bank["projected"], [
        ("direct", 4, G),
        ("single", 3, limited),
        ("best", 2, cheap),
    ]


def wire(G, n):
    W = [sorted({(r[0], r[1]) for r in g}) for g in G]
    Z = [(1 << len(z)) - 1 for z in W]
    cap = [
        tuple(
            sum(1 << j for j, (m, p) in enumerate(group) if m >> k & 1) for group in W
        )
        for k in range(39)
    ]
    P = [i for i in range(39) if all(0 < u < v for u, v in zip(cap[i], Z))]
    cases = []

    def visit(prefix, panels):
        # panels is the full set of feasible (surviving addresses, lost count, possible bills)
        if len(prefix) < n:
            for j in P:
                if prefix and j <= prefix[-1]:
                    continue
                new = []
                for A, b, M in panels:
                    a = [v & h for v, h in zip(M, cap[j])]
                    d = [v & ~h for v, h in zip(M, cap[j])]
                    if not all(a) or (b < 2 and not all(d)):
                        break
                    new.append((A | 1 << j, b, a))
                    if b < 2:
                        new.append((A, b + 1, d))
                else:
                    visit(prefix + (j,), new)
            return
        assert len(panels) == 1 + n + n * (n - 1) // 2
        demands = []
        for A, b, M in panels:
            for l, q in enumerate(M):
                Y = {}
                while q:
                    i = (q & -q).bit_length() - 1
                    q &= q - 1
                    Y.setdefault(W[l][i][1] & A, W[l][i])
                demands.append((A, l, Y))
        scores = []
        for bits in product([0, 1], repeat=n):
            t = sum(q << i for i, q in zip(prefix, bits))
            ordinary = hard = 0
            exact = 0
            named = 0
            for A, l, Y in demands:
                B = [(t & A) ^ p for p in Y]
                ordinary = max(ordinary, min(d.bit_count() for d in B))
                for i in prefix:
                    if A >> i & 1:
                        named += 1
                        exact += int(1 << i in B)
                        hard = max(
                            hard,
                            min((d.bit_count() for d in B if d >> i & 1), default=99),
                        )
            scores.append([ordinary, hard, named - exact, t])
        c = min(v[0] for v in scores)
        best = min([h, g, o, t] for o, h, g, t in scores)
        fixed = min([h, g, o, t] for o, h, g, t in scores if o == c)
        cases.append([list(prefix), c, best, fixed])

    visit((), [(0, 0, Z)])
    hist = Counter((c, b[0], f[0]) for q, c, b, f in cases)
    return {"records": cases, "histogram": sorted([*k, v] for k, v in hist.items())}


def marked():
    A = old(58, "calibrations_decoder")["survey"]["overlap"]

    def score(p):
        return sum(A[i][j] for i, j in enumerate(p))

    V = sorted([(score(p), p) for p in permutations(range(7))], reverse=True)
    total = V[0][0]
    assert total == 390 and V[0][1] == tuple(range(7))
    two = [
        [i, j, next(v for v in V if v[1][i] != i and v[1][j] != j)]
        for i, j in combinations(range(7), 2)
    ]
    disjoint = next(v for v in V if all(i != j for i, j in enumerate(v[1])))
    best = None
    for i, (fee, p) in enumerate(V):
        if best and fee < best[0]:
            break
        for j in range(i + 1, len(V)):
            b, q = V[j]
            if best and b < best[0]:
                break
            if all(x != y for x, y in zip(p, q)):
                key = (b, fee, p, q)
                best = max(key, best or key)
                break
    return {"two": two, "disjoint": disjoint, "fair": best}


def run(times=None, inputs=None):
    labels, panels = budgets()
    return {
        "sales": sales(),
        "labels": labels,
        "wire": {key: wire(g, n) for key, n, g in panels},
        "marked": marked(),
    }
