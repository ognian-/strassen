"""Rectangular cells, one at each of several distinct marked centres."""

from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations
from math import comb, factorial

from ..fiftysix import twinturns as old


def edges(names, active=None):
    """The sentinel stays on its actual path even when every other turn is fixed."""
    if active is None:
        return tuple(sorted(((a, b, b, a), m) for (a, b), m in old.board(names)))
    w = (0, *names)
    h = [j for j, x in enumerate(w) if not x or x in active]
    d = Counter()
    for i, k in zip(h, h[1:] + [0], strict=True):
        d[w[i], w[k], w[(i + 1) % len(w)], w[k - 1]] += 1
    return tuple(sorted(d.items()))


def volume(paths):
    # Self-loops contribute to the factorials but cancel from the Laplacian.
    v = Counter()
    for (a, b, _, _), m in paths:
        if a != b:
            v[a, b] += m
    return old.scaled(tuple(sorted(v.items())))


def labels(paths, active, mode):
    return labelled(paths, active, lambda a, b: old.forecast(a, b, mode))


def labelled(paths, active, predict):
    D, C = volume(paths)
    W = Counter()
    I = {k: Counter() for k in active}
    O = {k: Counter() for k in active}
    incoming = {k: Counter() for k in active}
    outgoing = {k: Counter() for k in active}
    for (a, b, u, t), m in paths:
        if a in O:
            O[a][u] += m
            outgoing[a][b, u] += m
        if b in I:
            q = predict(t, b)
            I[b][q] += m
            incoming[b][a, q] += m
            if a in O:
                W[a, b, u, q] += D * m
    g = {}
    for i in active:
        assert O[i].total() == I[i].total()
        for j in active:
            terms = Counter()
            for (v, u), h in outgoing[i].items():
                for (a, q), m in incoming[j].items():
                    f = C[i][a] - C[i][j] - C[v][a] + C[v][j]
                    terms[u, q] -= h * m * f
            for u in O[i]:
                for q in I[j]:
                    terms[u, q] += W[i, j, u, q]
            if i != j:
                assert all(sum(terms[u, q] for u in O[i]) == 0 for q in I[j])
                assert all(sum(terms[u, q] for q in I[j]) == 0 for u in O[i])
            g[i, j] = terms
    return D, g, I, O


def falling(n, k):
    return comb(n, k) * factorial(k)


def determinant(r):
    if not r:
        return 1
    if len(r) == 1:
        return r[0][0]
    return sum(
        (-1) ** sum(x > y for i, y in enumerate(p) for x in p[:i])
        * prodints(r[i][j] for i, j in enumerate(p))
        for p in permutations(range(len(r)))
    )


def prodints(v):
    h = 1
    for t in v:
        h *= t
    return h


def weights(d, n, a, b, r, exposed=True):
    """The two coefficients for an r-th falling moment, before applying -G."""
    assert d >= 2 and n >= 0 and 0 <= a <= d and 0 <= b <= d and r >= 0
    if not r:
        return Q(1), Q(0)
    if r > min(a, b) or (exposed and n < r):
        return Q(0), Q(0)
    scale = Q(falling(n, r), falling(n + d - 1, r)) if exposed else Q(1)
    if a == d or b == d:
        return scale * falling(min(a, b), r), Q(0)
    v = scale / falling(d - 1, r)
    return (
        v * falling(a, r) * falling(b, r),
        v * r * falling(a - 1, r - 1) * falling(b - 1, r - 1),
    )


def moments(table, cells, orders, loops, exposed=True):
    D, g, I, O = table
    rows = []
    for i, (q, u) in cells.items():
        d = I[i].total()
        if d == 1:
            raw = int(bool(I[i][q] and O[i][u] and (loops[i] or not exposed)))
            a, b = falling(raw, orders[i]), 0
        else:
            a, b = weights(d, loops[i], I[i][q], O[i][u], orders[i], exposed)
        rows.append(
            [a * (i == j) - b * Q(g[i, j][u, p], D) for j, (p, _) in cells.items()]
        )
    return determinant(rows)


def third(v):
    a, b, c, d, e, f = v
    return a * c * e + b * d * f


@lru_cache(maxsize=256)
def rectangular(paths, chosen, mode):
    return labels(paths, chosen, mode)
