"""Two counts after two losses, with specified sites backed up, versus one saved observation."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftythree.countcodes import build
from ._countpeak import brief, cover, minimal, optimum
from ._counts import FULL, answers, effects, losses, subs, table


def direct():
    raw = [{} for _ in range(1024)]
    for u, v in combinations(range(1024), 2):
        m = brief(table()[2][u][v])
        if m:
            a, b = answers(u, v)
            K = raw[u | v]
            p, q = K.get(m, ((100, 0, 0), (100, 0, 0)))
            K[m] = min(p, (a, u, v)), min(q, (b, u, v))
    for j in range(10):
        for i, D in enumerate(raw):
            if i >> j & 1:
                for m, (a, b) in raw[i ^ (1 << j)].items():
                    if m in D:
                        x, y = D[m]
                        D[m] = min(a, x), min(b, y)
                    else:
                        D[m] = a, b
    result = []
    W = effects()
    for i, G in enumerate(raw):
        T = FULL
        for u in subs(i):
            T &= ~W[u][i]
        Z = [
            int(cover(minimal([(m, v[j][0], 0) for m, v in G.items()]))[-1])
            for j in (0, 1)
        ]
        assert all((z >= 65536) == bool(T) for z in Z)
        result.append((Z, T))
    return result


def signatures():
    K, E, _, _, _ = table()
    P = build()

    def exact(game):
        S, _, cap, q, goals = game

        @cache
        def ok(v, k):
            return (
                not v or k > 0 and any(ok(v & ~g, k - 1) for g in goals if g & v & -v)
            )

        def can(B):
            r = {}
            for i, x in enumerate(S):
                if q >> i & 1:
                    r[x & B] = r.get(x & B, 0) | (1 << i)
            return all(ok(v, cap) for v in r.values())

        return can

    H = {j: exact(P[j]) for j in K}
    output = []
    for d in losses(2):
        J = 1023 ^ d
        Q = [i for i in K if not H[i](J)]
        v = FULL
        for u in subs(J):
            v &= ~effects()[u][J]
        R = [E[i] for i in range(len(E)) if v >> i & 1 and not set(E[i]) & set(Q)]
        output.append([d, Q, v.bit_count(), R])
    return output


def run(times, inputs):
    result = direct()
    L = []
    data = []
    for X in range(1024):
        feasible = []
        for P in subs(X):
            B = [X & (~D | P) for D in losses(2)]
            if any(result[z][1] for z in B):
                continue
            feasible.append(P)
            T = [X & (~D | P) for D in losses(1)]
            for j in (0, 1):
                q = sum(result[z][0][j] for z in B)
                s = q + sum(result[z][0][j] for z in T)
                L.append(
                    (
                        X.bit_count(),
                        P.bit_count(),
                        j,
                        (q - 1).bit_length(),
                        (s - 1).bit_length(),
                        q,
                        s,
                        X,
                        P,
                    )
                )
        if feasible:
            data.append(
                [
                    X,
                    [
                        p
                        for p in feasible
                        if not any(r != p and r & p == r for r in feasible)
                    ],
                ]
            )
    shapes = Counter(t[:5] for t in L)
    best = []
    for a, b, j in sorted({t[:3] for t in L}):
        rows = [t[3:] for t in L if t[:3] == (a, b, j)]
        best.append(
            [
                a,
                b,
                j,
                min(rows, key=lambda x: (x[2], x)),
                min(rows, key=lambda x: (x[3], x)),
            ]
        )
    extra = [[X, *[optimum(X, (1, 2), False, j) for j in (0, 1)]] for X in (1015, 1023)]
    return {
        "late": signatures(),
        "counts": sorted(shapes.items()),
        "minimum": data,
        "best": best,
        "combined": extra,
    }
