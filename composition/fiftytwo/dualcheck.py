"""Independent check of the unobserved case, in column-minor coordinates.

This solver enumerates complete partitions before using any rank condition.
It works with the dual three-plane (the rows of the moment map). It reads
neither the prior grouping tables nor the elimination program.
"""

from collections import Counter
from functools import cache
from itertools import combinations, permutations
from math import gcd, prod

T = tuple(combinations(range(6), 3))
I = tuple(tuple(int(i == j) for j in range(6)) for i in range(6))
GOAL = (2, 1, 1, 1, 1, 1)


def partitions(s, allow):
    if not s:
        yield ()
        return
    a, *others = s
    for d in (1, 2) if allow else (1,):
        for p in combinations(others, d):
            left = tuple(x for x in others if x not in p)
            if len(left) == 1:
                continue
            for tail in partitions(left, allow):
                yield ((a, *p), *tail)


def words(w):
    masks = [7, 28] if w == 444 else [(1 << w) - 1]
    return [
        tuple(i >> k & 1 for k in range(5))
        for i in range(32)
        if all((m & i).bit_count() % 2 == 0 for m in masks)
    ]


def group(B):
    codes = []
    indices = {b: i for i, b in enumerate(B)}
    for perm in permutations(range(5)):
        U = [tuple(b[i] for i in perm) for b in B]
        if all(x in indices for x in U):
            for v in B:
                codes.append(
                    tuple(indices[tuple(a ^ c for a, c in zip(x, v))] for x in U)
                )
    return sorted(set(codes))


def representatives(B):
    n = len(B)
    if n == 8:
        for G in partitions(tuple(range(n)), True):
            yield G, 1
        return
    seen = set()
    maps = group(B)
    changes = {
        (i, j): tuple((f[j] << (4 * f[i])) + (f[i] << (4 * f[j])) for f in maps)
        for i, j in combinations(range(n), 2)
    }
    # Four bits at each vertex give the partner. These codes are injective.
    for G in partitions(tuple(range(n)), False):
        key = sum(changes[e][0] for e in G)
        if key in seen:
            continue
        family = set(map(sum, zip(*(changes[e] for e in G))))
        assert family.isdisjoint(seen)
        seen.update(family)
        yield G, len(family)
    assert len(seen) == prod(range(1, 16, 2))


@cache
def det(u, v, z):
    return tuple(
        u[i] * (v[j] * z[k] - v[k] * z[j])
        + u[j] * (v[k] * z[i] - v[i] * z[k])
        + u[k] * (v[i] * z[j] - v[j] * z[i])
        for i, j, k in T
    )


@cache
def line(u, v):
    return tuple(det(u, v, q) for q in I)


@cache
def rank_one_or_more(u):
    return tuple(det(u, v, z) for v, z in combinations(I, 2))


def sparse_null(rows):
    # Reverse pivot order. Each later step keeps the row primitive.
    A = {}
    for eq in rows:
        L = {i: v for i, v in enumerate(eq) if v}
        while L:
            j = max(L)
            if j not in A:
                A[j] = L
                if len(A) == 20:
                    return []
                break
            old = A[j]
            a, b = L[j], old[j]
            parts = {
                k: b * L.get(k, 0) - a * old.get(k, 0)
                for k in L.keys() | old.keys()
                if k != j
            }
            d = gcd(*parts.values())
            L = {k: v // d for k, v in parts.items() if v}
    ans = []
    for j in range(20):
        if j in A:
            continue
        x = [0] * 20
        x[j] = 1
        for k, r in sorted(A.items()):
            v = -sum(a * x[i] for i, a in r.items() if i != k)
            if v:
                d = gcd(v, r[k])
                x = [u * (r[k] // d) for u in x]
                x[k] = v // d
        ans.append(x)
    return ans


@cache
def visible(B):
    facts = [rank_one_or_more(u) for u in (*I[1:], *B, GOAL)]
    for k in range(1, 6):
        facts.append(tuple(det(*t) for t in combinations(I[1:k] + I[k + 1 :], 3)))
        facts.append(line(I[k], GOAL))
    for L in combinations(I[1:], 3):
        p, q = tuple(x for x in I[1:] if x not in L)
        facts.append((*line(p, q), det(*L)))
        facts.append(tuple(r for u, v in combinations(L, 2) for r in line(u, v)))
    return tuple(facts)


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


def residual(G, B):
    edges = [(B[i], B[j]) for g in G for i, j in combinations(g, 2)]
    V = sparse_null(r for u, v in edges for r in line(u, v))
    if not V:
        return "rank"
    tests = visible(B) + tuple(
        rank_one_or_more(tuple(a - b for a, b in zip(u, v))) for u, v in edges
    )
    for H in tests:
        if not any(dot(r, v) for r in H for v in V):
            return "linear"
    return nonlinear(V, tests)


def nonlinear(V, tests):
    """Saturate by the necessary nonzero conditions using auxiliary variables."""
    import sympy as sp

    x = sp.symbols(f"x:{len(V)}")
    p = [sum(a * b for a, b in zip(u, x)) for u in zip(*V)]

    @cache
    def minor(i, j, k):
        if len({i, j, k}) < 3:
            return 0
        return (-1) ** ((i > j) + (j > k) + (i > k)) * p[
            T.index(tuple(sorted((i, j, k))))
        ]

    equations = set()
    # Expand the first vector of the second bracket in the basis
    # of the first bracket. The identity extends to zero brackets too.
    for i, j, k in T:
        for l, m, n in T:
            v = sp.expand(
                minor(i, j, k) * minor(l, m, n)
                - minor(l, j, k) * minor(i, m, n)
                - minor(i, l, k) * minor(j, m, n)
                - minor(i, j, l) * minor(k, m, n)
            )
            if v:
                equations.add(v)

    def reduce(polys, s=()):
        B = sp.groebner(sorted(polys, key=str), *s, *x, domain=sp.QQ)
        return tuple(v for v in B if not v.has(*s))

    current = reduce(equations)
    requirements = set()
    for H in tests:
        rows = {tuple(dot(r, v) for v in V) for r in H}
        A, piv = sp.Matrix(sorted(rows)).rref()
        assert piv
        requirements.add(tuple(tuple(u) for u in A.tolist()[: len(piv)]))
    for Q in sorted(requirements, key=lambda p: (len(p), p)):
        t = sp.symbols(f"y:{len(Q)}")
        eq = 1 - sum(y * dot(f, x) for y, f in zip(t, Q))
        current = reduce([*current, eq], t)
        if current == (1,):
            return "saturation"
    return "remaining"


def run(times, inputs):
    result = []
    for w in (3, 4, 5, 444):
        B = words(w)
        L = tuple((1, *x) for x in B)
        classes = Counter()
        total = Counter()
        alive = []
        for G, n in representatives(B):
            decision = residual(G, L)
            classes[decision] += 1
            total[decision] += n
            if decision == "remaining":
                alive.append(G)
        result.append([w, dict(classes), dict(total), alive])
    return result
