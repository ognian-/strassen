"""Weighted marks, path tariffs and priced terminal padding."""

from collections import Counter
from functools import cache
from itertools import product

from .common import past


def menus():
    data = past(45, "jets")
    w = Counter(x for t in past(34, "optics")["jets"] for x in t)
    b, c = data["added"]
    a, d, P, *_ = past(49, "jets")

    def label(x):
        return sum(x & t == t for t in data["code"]) % 2

    @cache
    def solve(g, p, q):
        pure = len(set(map(label, g))) == 1
        if pure and all(k == 9 for k in p + q):
            return (
                sum(w[x] for x in g if x < 128) * max(len(p), len(q)),
                (9, len(p), len(q)),
            )
        if b in g and not p or c in g and not q:
            return None
        opts = []
        for i in range(9):
            if (p and p[0] != i) or (q and q[0] != i):
                continue
            f = frozenset(x for x in g if x >> i & 1)
            if not f or f == g:
                continue
            A, B = [
                solve(h, p[1:] if b in h else (), q[1:] if c in h else ())
                for h in (f, g - f)
            ]
            if A and B:
                opts.append(
                    (sum(w[x] for x in g if x < 128) + A[0] + B[0], (i, A[1], B[1]))
                )
        return min(opts, default=None)

    def audit(u, v):
        z = solve(frozenset(w) | {b, c}, tuple(u), tuple(v))
        return [u, v, z]

    def admissible(n):
        from itertools import permutations

        for k in range(n + 1):
            for x in permutations(range(9), k):
                yield [*x, *([9] * (n - k))]

    for source in (a, d, P):
        rows = []
        for u, v in product(*(admissible(len(t)) for t in source)):
            if u[0] != v[0]:
                continue
            r = audit(u, v)[-1]
            if r:
                assert any(j == i and j != 9 and (b ^ c) >> j & 1 for i, j in zip(u, v))
                rows.append([u, v, *r])
        yield source, rows


def costs(source, row):
    u, v, z, _ = row
    b, c = 128, 257
    W = [sum(i != j and j != 9 for i, j in zip(a, q)) for a, q in zip(source, (u, v))]
    joint = 0
    for i, j, k, l in zip(u, v, *source):
        assert i == j and i != 9
        joint += int(i != k and j != l)
        if (b ^ c) >> i & 1:
            break
    return (z, *W, joint, u.count(9), v.count(9))


def optimize(data, a, b, p, q, share):
    fees = [
        z + a * i + b * j + p * h + q * k - int(share) * min(a, b) * v
        for z, i, j, v, h, k in data
    ]
    return (min(fees), tuple(i for i, v in enumerate(fees) if v == min(fees)))


def nearby(P):
    for k in range(2):
        for j in range(len(P[k])):
            for i in range(9):
                if i not in P[k]:
                    T = [q[:] for q in P]
                    T[k][j] = i
                    yield [k, j, i], T


def lines(F, a, b, p, q):
    # Quote one price per mark, scaled simultaneously. Padding prices fixed.
    from fractions import Fraction as R

    out = []
    for share in (False, True):
        L = [
            (z + p * h + q * k, a * i + b * j - int(share) * min(a, b) * v)
            for z, i, j, v, h, k in F
        ]
        t = {R(0)}
        for x, y in L:
            for u, v in L:
                if y != v and (u - x) * (y - v) > 0:
                    t.add(R(u - x, y - v))
        knots = []
        for t0 in sorted(t):
            fees = [x + t0 * y for x, y in L]
            tied = [i for i, f in enumerate(fees) if f == min(fees)]
            slope = min(L[i][1] for i in tied)
            after = [i for i in tied if L[i][1] == slope]
            if t0 == 0 or len(after) < len(tied):
                knots.append([str(t0), tied, after])
        out.append(knots)
    return out


def run(times, inputs):
    result = []
    for P, R in menus():
        D = [costs(P, r) for r in R]
        catalog = []
        for delta, T in nearby(P):
            F = [costs(T, r) for r in R]
            for a, b in [(1, 2), (2, 1), (1, 3), (3, 1)]:
                for p, q in ((0, 0), (1, 1), (1, 4), (4, 1), (50, 50)):
                    x, y = lines(F, a, b, p, q)
                    if x != y:
                        catalog.append([delta, a, b, p, q, x, y])
        examples = []
        for delta, T in nearby(P):
            F = [costs(T, r) for r in R]
            best = None
            for b0 in range(1, 151):
                for a, b in ((1, 2), (2, 1), (1, 3), (3, 1)):
                    x, y = [optimize(F, a * b0, b * b0, 1, 1, t) for t in (False, True)]
                    if not set(x[1]) & set(y[1]):
                        best = [delta, b0, a, b, x, y]
                        break
                if best:
                    break
            if best:
                examples.append(best)
        result.append(
            {
                "initial": P,
                "rows": R,
                "coeffs": D,
                "switches": catalog,
                "strict": examples,
            }
        )
    return result
