"""Eliminate isolated batches and retain irreducible two-call exceptions."""

from collections import Counter
from itertools import combinations, permutations, product
from subprocess import check_output

from ..fiftythree._batches import IDLE, LOCAL, triples
from ..fiftythree._loads import MASK, table


def profiles(exe, a, w):
    data = " ".join(map(str, [w, len(a), *MASK, *a])) + "\n"
    T = check_output([str(exe)], input=data, text=True)
    Y = {}
    f = table(a)[0]
    for line in T.splitlines():
        p, *L = map(int, line.split())
        key = tuple(L[:w])
        rows = tuple(tuple(L[i : i + w + 1]) for i in range(w, len(L), w + 1))
        assert rows and all(len(row) == w + 1 for row in rows)
        states = [p]
        for j in key:
            states.append(states[-1] | (1 << j if j < 3 else 0))
        assert all(
            all(x >= f[t] for x, t in zip(row, states, strict=True)) for row in rows
        )
        if w == 2:
            args = tuple([0, 1, 2, LOCAL, IDLE][v] for v in key)
            assert list(rows) == triples(a, p, args)
        Y[p, key] = rows
    return Y


def stubs(k):
    # A star, allowing missing outer endpoints on some calls.
    for side in [0, 1]:
        for colors in combinations(range(3), k):
            for flags in product(range(2), repeat=k):
                if k == 1 and side == 1 and flags[0]:
                    continue
                yield (
                    tuple([side] + [side ^ 1] * sum(flags)),
                    tuple(
                        (c, (0, 1 + sum(flags[:j])) if flags[j] else (0,))
                        for j, c in enumerate(colors)
                    ),
                )
    if k == 3:
        # Three calls with two distinct inside vertices.
        for m, c, d in product(range(3), repeat=3):
            if m in [c, d]:
                continue
            for f, g in product(range(2), repeat=2):
                yield (
                    (0, 1) + (1,) * f + (0,) * g,
                    (
                        (m, (0, 1)),
                        (c, (0, 2) if f else (0,)),
                        (d, (1, 2 + f) if g else (1,)),
                    ),
                )


def patterns(q, events, w):
    for calls in permutations(range(w), len(events)):
        for assign in product(range(len(q)), repeat=w - len(calls)):
            P = [[4] * w for v in q]
            for j, (c, I) in zip(calls, events, strict=True):
                for i in I:
                    P[i][j] = c
            for j, i in zip(
                [j for j in range(w) if j not in calls], assign, strict=True
            ):
                P[i][j] = 3
            yield tuple(map(tuple, P))


def batch(q, M, Z, flags, w):
    t = tuple(range(w, 0, -1)) + (w,)
    return min(
        max(map(sum, zip(*chosen, t, strict=True)))
        for P in M
        for chosen in product(
            *(Z[s][p, r] for s, p, r in zip(q, flags, P, strict=True))
        )
    )


def key(q, flags, e):
    c, I = e
    return c, tuple(sorted((q[i], flags[i]) for i in I))


def prices(exe, A, w):
    sizes = table(A[0])[0]
    assert sizes == table(A[4])[0]
    Z = [profiles(exe, A[i], w) for i in [0, 4]]
    counts = Counter()
    D = {}
    bad = []
    for k in range(1, w + 1):
        for q, E in stubs(k):
            sets = [sum(1 << c for c, V in E if i in V) for i in range(len(q))]
            M = list(patterns(q, E, w))
            for flags in product(*[[t for t in range(8) if not t & p] for p in sets]):
                actual = batch(q, M, Z, flags, w)
                if k == 1:
                    D[key(q, flags, E[0])] = actual
                    continue
                best = 99
                for order in permutations(E):
                    f = list(flags)
                    limit = 0
                    for e in order:
                        c, V = e
                        weight = D[key(q, f, e)]
                        score = weight + sum(
                            sizes[f[i]] for i in range(len(f)) if i not in V
                        )
                        limit = max(limit, score)
                        for i in V:
                            f[i] |= 1 << c
                    best = min(best, limit)
                counts[k, actual - best] += 1
                if actual < best:
                    bad.append([actual, best, q, E, flags])
    assert bad == (
        []
        if w == 2
        else [[9, 10, (0, 1), ((1, (0, 1)), (2, (0,))), z] for z in [(0, 4), (1, 1)]]
    )
    single = {
        (s, p, c): D[c, ((s, p),)]
        for s, p, c in product(range(2), range(8), range(3))
        if not p >> c & 1
    }
    joint = {
        (p, q, c): D[c, ((0, p), (1, q))]
        for p, q, c in product(range(8), range(8), range(3))
        if not (p | q) >> c & 1
    }
    return joint, single, bad, sorted(counts.items())
