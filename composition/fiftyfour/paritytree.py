"""Direct four-decision game. Terminal mixed strategies and adversaries."""

from fractions import Fraction as Q
from functools import cache
from itertools import permutations, product
from math import lcm

from ..fiftythree.tariffs import bound, individual
from .pathprices import cohorts, tariff


def game(n=4):
    assert n == 4
    N = 1 << n
    full = (1 << N) - 1
    cols = [
        sum(1 << x for x in range(N) if (x & j).bit_count() % 2) for j in range(1, N)
    ]
    tables = []
    for I in permutations(range(n)):
        for t in range(N):
            m = [
                1 << (sum(((x >> i) & 1) << k for k, i in enumerate(I)) ^ t)
                for x in range(N)
            ]
            tables.append(
                [
                    [
                        sum(w for j, w in enumerate(m[o : o + 8]) if a >> j & 1)
                        for a in range(256)
                    ]
                    for o in (0, 8)
                ]
            )

    @cache
    def norm(a, b):
        return min((L[a & 255] + R[a >> 8], L[b & 255] + R[b >> 8]) for L, R in tables)

    seen = {}

    def explore(A, B):
        assert A & B == 0
        if (A, B) in seen:
            return seen[A, B][0]
        opts = set()
        for safe, M in product((0, 1), cols):
            S = set()
            for R in [M, full ^ M]:
                C = A & R
                D = (B & R) | (0 if safe else A ^ C)
                if C | D:
                    S.add(norm(C, D))
            if A and not safe:
                S.add(norm(0, A))
            if (A, B) in S:
                continue
            kids = tuple(sorted(explore(*t) for t in sorted(S)))
            opts.add((safe, kids))
        j = len(seen)
        seen[A, B] = [j, A, B, norm(0, A | B)[1], sorted(opts)]
        return j

    assert explore(full, 0) == len(seen) - 1
    return list(seen.values())


def payoffs(T, c):
    words = [i for i in range(16) if T >> i & 1]
    actions = list(product(range(3), repeat=4))
    return (
        words,
        actions,
        [
            [
                sum(c if x == 2 else 12 * (x ^ (v >> i & 1)) for i, x in enumerate(q))
                for q in actions
            ]
            for v in words
        ],
    )


def terminal(T, c):
    from scipy.optimize import linprog

    words, actions, A = payoffs(T, c)
    R = linprog(
        [0] * 81 + [1],
        [r + [-1] for r in A],
        [0] * len(A),
        [[1] * 81 + [0]],
        [1],
        bounds=[(0, None)] * 81 + [(None, None)],
        method="highs",
    )
    assert R.success
    v = Q(R.fun).limit_denominator()

    def exact(Z):
        p = {i: Q(x).limit_denominator() for i, x in enumerate(Z) if abs(x) > 1e-8}
        assert sum(p.values()) == 1 and min(p.values()) > 0
        return p

    x = exact(R.x[:-1])
    y = exact(-R.ineqlin.marginals)
    assert max(sum(r[i] * w for i, w in x.items()) for r in A) == v
    assert min(sum(r[i] * w for i, w in y.items()) for r in zip(*A)) == v
    return [
        str(v),
        [[actions[i], str(w)] for i, w in x.items()],
        [[words[i], str(w)] for i, w in y.items()],
    ]


def pay(G, costs, u, p, s):
    val = []
    for j, C, D, T, L in G:
        v = costs[T] + s * int(T.bit_count() > 1)
        for safe, I in L:
            v = min(v, (p if safe else u) + max(val[i] for i in I))
        val.append(v)
    return val[-1]


def caps(G, costs, s):
    @cache
    def best(j, r, p):
        _, _, _, T, L = G[j]
        v = costs[T] + s * int(T.bit_count() > 1)
        for safe, I in L:
            if safe and p or not safe and r:
                v = min(v, max(best(i, r + safe - 1, p - safe) for i in I))
        return v

    rows = []
    for p in range(5):
        row = [best(len(G) - 1, r, p) for r in range(8)]
        assert row.index(0) == bound(4, p, 1)
        rows.append(row)
    return rows


def run(times, inputs):
    G = game()
    T = sorted({row[3] for row in G})
    proof = []
    cap = {}
    costs = {}
    for c in range(1, 7):
        certs = {t: terminal(t, c) for t in T}
        proof.append([c, sorted(certs.items())])
        costs[c] = {t: Q(v[0]) for t, v in certs.items()}
        for s in (0, 3, 12):
            cap[c, s] = caps(G, costs[c], s)
    unit = lcm(*(x.denominator for H in costs.values() for x in H.values()))
    scaled = {c: {t: int(v * unit) for t, v in H.items()} for c, H in costs.items()}
    wins = 0
    count = 0
    for u, p, c, s in cohorts():
        y = Q(pay(G, scaled[c], u * unit, p * unit, s * unit), unit)
        assert (
            y
            == tariff(4, u, p, c, s)[0]
            == min(4 * p, 7 * u, 4 * c + s, 4 * u + 12 + s)
        )
        wins += y < min(individual(4, u, p, c, s))
        count += y < min(
            i * p + j * u + v for i, r in enumerate(cap[c, s]) for j, v in enumerate(r)
        )
    return {
        "states": len(G),
        "actions": sum(len(r[-1]) for r in G),
        "terminal": proof,
        "beats": [wins, count],
        "caps": [[k, [[str(v) for v in r] for r in R]] for k, R in sorted(cap.items())],
    }
