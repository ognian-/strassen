"""Common normalization on a pair and a four-circuit with an observed center."""

from fractions import Fraction as Q
from functools import cache
from itertools import combinations, permutations
from math import gcd

import numpy as np

from .moments import I, case, dot, fourcenter, quadval, signs, types, wedge


@cache
def residual(xs):
    # Three signals s_i-p_i 1 together with lambda have zero determinant.
    eq = []
    W = [(x[2:], quadval(x)) for x in xs]
    for (a, A), (b, B), (c, C) in combinations(W, 3):
        F = []
        for i, j, k, l in permutations(range(4)):
            h = (i, j, k, l)
            sg = (-1) ** sum(x > y for x, y in combinations(h, 2))
            F.append(
                sg
                * (
                    a[i] * b[j] * c[k] * I[l]
                    - b[j] * c[k] * A[l]
                    - a[i] * c[k] * B[l]
                    - a[i] * b[j] * C[l]
                )
            )
        eq.append(sum(F))
    return eq


def requirements(r, others, matched, cut):
    A = signs(r)
    allowed = [A[0], *others]
    S = [x for x in A if x not in allowed]
    eq = []
    bad = [[I[j]] for j in range(4)]
    for i, j, k in combinations(range(4), 3):
        bad.append([I[i] - I[j], I[j] - I[k]])
    for x in set(A):
        z = np.subtract(wedge(x[2:], I[:4]), wedge((1,) * 4, quadval(x)))
        if x in allowed:
            eq.extend(z)
        else:
            bad.append(z)
    for i, j in matched:
        cnt, cond = fourcenter(S[i], S[j])
        eq.extend(cnt)
        bad.extend(cond)
    if cut:
        N = [S[i] for i in range(len(S)) if not any(i in t for t in matched)]
        eq.extend(residual(tuple(N)))

    def matrix(v):
        return tuple(sorted({tuple(map(int, x[:8])) for x in v if any(x[:8])}))

    return matrix(eq), tuple(map(matrix, bad))


def rank(M, q):
    # Integer elimination on lambda, p*lambda evaluated at p=q.
    basis = {}
    a, b = q.numerator, q.denominator
    for j, u in enumerate(M):
        v = [x * b + y * a for x, y in zip(u[:4], u[4:])]
        for k in sorted(basis):
            if v[k]:
                w = basis[k]
                v = [w[0][k] * x - v[k] * y for x, y in zip(v, w[0])]
        if any(v):
            k = next(i for i, x in enumerate(v) if x)
            g = gcd(*v)
            basis[k] = ([x // g for x in v], j)
            if len(basis) == 4:
                break
    return tuple(q[1] for q in basis.values())


def valid(M, N, z):
    if z in (1, -1):
        return False
    r = len(rank(M, z))
    return r < 4 and all(len(rank(M + q, z)) > r for q in N)


def check(M, N):
    import sympy as sp

    # A nonzero pivot minor at one of five arguments has maximal symbolic rank.
    P = (0, 2, -2, 3, -3)
    v = max((rank(M, t) for t in P), key=len)
    # A nonzero (r+1)-minor can also be witnessed on five arguments.
    if len(v) < 4 and all(any(len(rank(M + q, t)) > len(v) for t in P) for q in N):
        return ["generic"]
    x = sp.Symbol("x")
    D = sp.Matrix([[a + b * x for a, b in zip(M[j][:4], M[j][4:])] for j in v])
    for mask in combinations(range(4), len(v)):
        h = D[:, mask].det()
        if sp.Poly(h, x).as_expr() != 0:
            return [
                str(t)
                for t in sp.polys.polytools.ground_roots(h, x)
                if valid(M, N, Q(str(t)))
            ]
    raise AssertionError


def branches(r):
    A = signs(r)
    T = sorted({x for x in A if x[1] < 0 and sum(x[2:]) == 0})
    for k in (5, 6):
        yield (r, (), k)
    for x in T:
        # At four central slots, even two singleton columns with one
        # additional central pair leave at least two noncentral pairs.
        if len(set(A)) == 8:
            yield r, (x,), 2
        else:
            for k in (3, 4):
                yield r, (x,), k
    for x, y in combinations(T, 2):
        if x[2:] == tuple(-p for p in y[2:]):
            yield r, (x, y), 4


def forced(M, N, t):
    # lambda=s - B*1. Constant, linear and quadratic coefficients.
    import sympy as sp

    def coeff(u):
        return dot(t, u[:4]), dot(t, u[4:]) - sum(u[:4]), -sum(u[4:])

    v = next((coeff(u) for u in M if any(coeff(u))), None)
    if v is None:
        return all(any(any(coeff(u)) for u in q) for q in N)
    x = sp.Symbol("x")
    roots = sp.polys.polytools.ground_roots(
        sum(int(a) * x**j for j, a in enumerate(v)), x
    )
    return any(valid(M, N, Q(str(z))) for z in roots)


def run(times, inputs):
    from .moments import outputs

    jobs = [t for r in types("24") for t in branches(r)]
    results = []
    for (r, additional, k), (log, records) in zip(
        jobs, outputs(case("24", *q) for q in jobs), strict=True
    ):
        survivors = 0
        residuals = 0
        for mask, dim, L in records:
            matches = [divmod(t, 16) for t in L]
            M, N = requirements(r, additional, matches, not additional and k == 5)
            if not additional:
                assert not check(M, N)
                continue
            if not forced(M, N, additional[0][2:]):
                continue
            survivors += 1
            assert k == 3 and len(set(signs(r))) == 16
            S = [x for x in signs(r) if x not in [signs(r)[0], *additional]]
            pending = [x for i, x in enumerate(S) if mask >> i & 1]
            assert len(pending) == 8
            for w in combinations(pending, 3):
                left = tuple(t for t in pending if t not in w)
                rows = residual(w) + residual(left)
                R = M + tuple(tuple(map(int, v[:8])) for v in rows)
                assert not forced(R, N, additional[0][2:])
                residuals += 1
        results.append([r, additional, k, log, survivors, residuals])
    return results
