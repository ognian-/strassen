"""Tree continuations at any extra marked slot, then one retained loop."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import gcd, lcm

from ..fortyseven.common import get
from ..lvii_pilot.boundary import relative

REQUIRES = ("slopepairs",)


def pins(N):
    O = [N // gcd(i, N) for i in range(N)]
    V = Counter(O)
    result = []
    example = []
    for h in sorted(V):
        z = O.index(h)
        groups = [{}, {}, {}]
        full = sum(
            V[m] * V[n] * V[h] // V[lcm(m, n, h)] for m, n in product(V, repeat=2)
        )
        D = defaultdict(set)
        for x, y in product(range(N), repeat=2):
            A = (O[x], O[y], O[(x + y) % N], O[x - y])
            B = A + (O[x - z], O[(x + z) % N], O[y - z], O[(y + z) % N])
            C = B + tuple(
                O[(x + i * y + j * z) % N] for i, j in product((-1, 1), repeat=2)
            )
            if not example and B in groups[1] and C[8:] != groups[1][B][2]:
                example = [
                    h,
                    z,
                    list(groups[1][B][:2]),
                    [x, y],
                    B,
                    groups[1][B][2],
                    C[8:],
                ]
            groups[0][A] = True
            groups[1][B] = x, y, C[8:]
            groups[2][C] = True
            if O[x] == O[y] == 3:
                D[A].add((B, C))
        row = list(map(len, groups))
        assert row[0] <= row[1] <= row[2] <= full
        result.append([h, *row, full, sum(map(len, D.values()))])
    return result, example


def integral(labels):
    # Unit-pivot elimination of actual measurement rows. A unit pivot
    # at every step gives both the rank and a primitive span certificate.
    n = len(labels)
    D = {}
    for i, W in enumerate(labels):
        for j, t in enumerate(W):
            D.setdefault((j, t), [0] * n)[i] = 1
    rows = list(dict.fromkeys(tuple(w) for w in D.values()))
    basis = {}
    while rows:
        pivot = next(
            (
                (r, i)
                for r, a in enumerate(rows)
                for i, x in enumerate(a)
                if abs(x) == 1
            ),
            None,
        )
        if pivot is None:
            break
        j, p = pivot
        A = rows.pop(j)
        w = tuple(x * A[p] for x in A)
        basis[p] = w
        B = []
        for r in rows:
            if r[p]:
                r = tuple(x - r[p] * s for x, s in zip(r, w, strict=True))
            if any(r):
                B.append(r)
        rows = list(dict.fromkeys(B))
    if rows:
        from sympy import Matrix
        from sympy.matrices.normalforms import smith_normal_form

        A = smith_normal_form(Matrix(rows))
        diagonal = [abs(int(x)) for x in A.diagonal() if x]
    else:
        diagonal = []
    return len(basis) + len(diagonal), sorted(x for x in diagonal if x > 1)


def tail(t, x, y):
    # x + sign*y, followed by one of the two repeats
    return tuple(
        (t[(x + s * y) % len(t)], t[(a * x + s * b * y) % len(t)])
        for s in (1, -1)
        for a, b in [(2, 1), (1, 2)]
    )


def price(N, pars):
    t = [N // gcd(x, N) for x in range(N)]
    G = defaultdict(dict)
    for x, y in product(range(N), repeat=2):
        G[t[x], t[y]].setdefault(relative(N, x, y), (x, y))
    ranks = [0] * 5
    visible = [0] * 5
    smith = [Counter() for _ in range(5)]
    splits = Counter()
    misses = []
    changed = []
    for (m, n), groups in sorted(G.items()):
        words = list(groups.values())
        assert len(words) == Counter(t)[gcd(m, n)]
        A = [(t[x - y], t[(x + y) % N]) for x, y in words]
        B = [tail(t, x, y) for x, y in words]
        R = [tuple(j for _, j in v) for v in B]
        C = [(*a, *r) for a, r in zip(A, R, strict=True)]
        D = [(*a, *b) for a, b in zip(A, B, strict=True)]
        E = [(a, *b) for a, b in zip(A, B, strict=True)]
        F = [
            (
                *row,
                *(
                    (t[(u + s * v) % N], t[(2 * u + s * v) % N], t[(3 * u + s * v) % N])
                    for u, v in [(x, y), (y, x)]
                    for s in (-1, 1)
                ),
            )
            for row, (x, y) in zip(E, words, strict=True)
        ]
        data = []
        for i, V in enumerate((A, C, D, E, F)):
            rank, bad = integral(V)
            ranks[i] += rank
            visible[i] += len(set(V))
            smith[i].update(bad)
            data.append([len(set(V)), rank])
        assert data[1][0] == data[2][0] == data[3][0]
        if len(set(A)) < len(words) or data[0][1] < len(words):
            changed.append([[m, n], len(words), data])
        U = [list(w) for w in A]
        flags = [len(set(A))]
        for pairs in pars:
            for i, (x, y) in enumerate(words):
                U[i].extend(t[(u * x + v * y) % N] for u, v in pairs)
            flags.append(len({tuple(w) for w in U}))
        assert flags[1] == len(set(C))
        k = flags.index(len(words))
        splits[k] += 1
        if k >= 2:
            index = next(
                (i, j) for i, j in combinations(range(len(words)), 2) if C[i] == C[j]
            )
            misses.append([[m, n], flags, [words[q] for q in index]])
    return {
        "size": N,
        "pair_states": sum(map(len, G.values())),
        "covered": len(G),
        "visible": visible,
        "ranks": ranks,
        "bad": [sorted(b.items()) for b in smith],
        "cost_by_layer_pair": sorted(splits.items()),
        "misses": misses,
        "readings": changed,
        "pins": pins(N),
    }


def run(times, inputs):
    z = get("slopepairs", inputs)
    pars = []
    for row in z[:2]:
        pars.append(
            sorted(
                {
                    (x, sign * y)
                    for a, b, *_ in row["fresh"]
                    for x, y in [(a, b), (b, a)]
                    for sign in (-1, 1)
                }
            )
        )
    return [price(n, pars) for n in (3, 35, 36, 60, 70)]
