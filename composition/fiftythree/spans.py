"""Component budgets, and the two-singleton alternatives on the eight side."""

from collections import Counter
from functools import cache
from itertools import combinations, permutations

import sympy as sp

from ..twentyeight.square import columns, viable
from .singletons import table


def remove(p, z):
    # Only use a ten-slot cut at which both factor sums are direct.
    if any(sum(t[j] for t in p) != 7 for j in (2, 3)):
        return None
    for J in combinations_list(p):
        if sum(p[i][1] for i in J) + z != 10 or sum(p[i][2] for i in J) != 4:
            continue
        if any(t[0] > 1 for i, t in enumerate(p) if i not in J):
            return J
    return None


def combinations_list(p):
    for k in range(1, 5):
        yield from combinations(range(len(p)), k)


def pure(p):
    return sum(t[0] == 1 and t[1] == 2 and t[-1] == 1 for t in p)


def profiles(side):
    results = []
    for d, p, s, z, _ in table(side):
        if side == 7 and s:
            continue
        n = sum(t[-1] * (t[1] == t[0] + 1) for t in p)
        killed = remove(p, z) if side == 7 else None
        results.append([d, s, pure(p), n, z, p, killed])
    return results


def combine(P, Q):
    kept = Counter()
    for d, s, u, p, x, R, J in P:
        if J is not None:
            continue
        assert u >= {7: 5, 8: 4, 9: 3}[d]
        if d == 8 and u == 4:
            assert sorted(t[1] for t in R) == [2, 2, 2, 2, 3, 5]
        for e, a, v, q, y, S, _ in Q:
            if d + e > 17:
                continue
            if a == 2 and p >= 4 and q >= 4:
                case = "XXVIII"
            elif d + e == 17:
                assert v >= 1 and (u >= 5 or v >= 2)
                case = "complement"
            elif a == 0:
                assert q == 8
                case = "eight pairs"
            elif a == 2:
                assert p >= 5 and q >= 3
                case = "two singletons"
            elif q >= 6:
                case = "six after one"
            else:
                assert d == 7 and e == 9 and u >= 5 and a == 1 and v >= 5
                case = "five after one"
            kept[d, e, case] += 1
    return [[*k, c] for k, c in sorted(kept.items())]


@cache
def pat(g):
    return tuple(g.index(v) for v in g)


def matching(vs):
    P = []
    for i, x in enumerate(vs):
        v = []
        for j, y in enumerate(vs[:i]):
            if pat(x) == pat(y) and viable(x, y):
                v.append(1 << j)
        P.append(v)

    @cache
    def best(M):
        if M == 0:
            return 0
        i = M.bit_length() - 1
        w = M ^ (1 << i)
        return max([best(w)] + [1 + best(w ^ k) for k in P[i] if w & k])

    return best(16383)


t = sp.Symbol("t")


def aspoly(i):
    return sp.Integer(i) if abs(i) == 1 else (t if i == 2 else -t)


@cache
def valid(ps):
    A = [(aspoly(i), aspoly(j)) for i, j in ps]
    x, y = A[0]
    u, v = A[1]
    p = sp.gcd_list([(a - x) * (v - y) - (b - y) * (u - x) for a, b in A[2:]])
    if p == 0:
        return ("all",)
    return tuple(
        sorted(
            s
            for s in sp.ground_roots(p, t)
            if s not in (0, 1, -1) and (x * v - y * u).subs(t, s) != 0
        )
    )


def run(times, inputs):
    P, Q = profiles(7), profiles(8)
    sizes = combine(P, Q)
    stats = Counter()
    checks = Counter()
    for a in combinations(range(1, 8), 4):
        for b in permutations(range(1, 8), 4):
            vs = list(columns((0, *a), (0, *b)))
            k = matching(vs)
            stats[k] += 1
            if k < 3:
                continue
            for v, w in combinations(vs, 2):
                if viable(v, w):
                    p = tuple(sorted(set(zip(v, w))))
                    checks[len(p)] += 1
                    assert not valid(p)
    return {
        "rows": P,
        "columns": Q,
        "cases": sizes,
        "matching": stats,
        "valencies": checks,
    }
