"""Simultaneous quotient matches followed by multiplicity bounds."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import prod

from ..fortyfive.incidences import cells, matching
from ..fortyseven.common import get


def check(a, b):
    # A compression of an eight-dimensional diagonal to dimension
    # seven changes nullity by at most one at each scalar.
    A, B = Counter(a), Counter(b)
    return max(abs(A[x] - B[x]) for x in A.keys() | B.keys()) <= 2


def supports(X, Y):
    """If the joint nullity increases, the deleted line must point
    along one common projective direction from each tight value."""
    tight = [x for x in Y if Y[x] == X[x] + 2]
    if not tight:
        return True
    for a, b in combinations(X, 2):
        if a in tight or b in tight:
            continue
        if all(
            (a[0] - x[0]) * (b[1] - x[1]) == (b[0] - x[0]) * (a[1] - x[1])
            for x in tight
        ):
            return True
    return False


def certificate(A, B, origin, others, X, Y):
    """Integer collinearity polynomials that must vanish to escape the generic test."""

    def sample(t):
        P = [tuple(x + t * y for x, y in zip(s, r)) for s, r in product(A, B)]
        u = P[origin]

        def apply(x):
            return tuple(
                (P[v][j] - u[j]) * x[i] + (u[i] - P[v][i]) * x[j] for i, j, v in others
            )

        return [apply(x) for x in A], [
            apply([w - t * j for w, j in zip(u, x)]) for x in B
        ]

    rows = list(zip(*(x + y for x, y in map(sample, [0, 1, 2, 3, 4, 9]))))
    U, V = [{r[-1]: r for r in G} for G in [rows[:8], rows[8:]]]
    if supports(X, Y):
        X, Y, U, V = Y, X, V, U
    assert not supports(X, Y) and set(U) == set(X) and set(V) == set(Y)
    tight = [x for x in Y if Y[x] == X[x] + 2]
    result = set()
    for a, b in combinations(X, 2):
        if a in tight or b in tight:
            continue
        for x in tight:
            vals = tuple(
                (u[0] - w[0]) * (v[1] - w[1]) - (u[1] - w[1]) * (v[0] - w[0])
                for u, v, w in zip(U[a], U[b], V[x])
            )
            if vals[-1]:
                result.add(vals)
                break
        else:
            raise AssertionError
    return result


def run(times, inputs):
    log = []
    polys = set()
    for rel, m, paired, _, excluded in get("wires"):
        if excluded or not paired:
            continue
        A, B = [
            [
                s
                for s in product((1, -1), repeat=4)
                if all(prod(((1, h) + s)[i] for i in q) == 1 for q in rel)
            ]
            * m
            for h in (1, -1)
        ]
        rows = []
        # Each scalar equality after clearing differences is a quadratic.
        # Constant/leading coefficients have magnitude <=4, middle <=8.
        tests = {
            Fraction(a, b)
            for a in range(-8, 9)
            for b in range(1, 9)
            if abs(a) != b and a
        }
        for t in sorted(tests | {Fraction(9)}):
            a, b = t.denominator, t.numerator
            P = [tuple(a * x + b * y for x, y in zip(s, r)) for s, r in product(A, B)]
            masks = cells(P, paired)
            count = forced = passed = joint = 0
            witness = None
            for z in sorted(masks):
                if z.bit_count() < 3:
                    continue
                Q = matching(
                    [[j for j in range(8) if z >> (i * 8 + j) & 1] for i in range(8)]
                )
                if len(Q) < 3:
                    continue
                count += 1
                u = P[8 * Q[0][0] + Q[0][1]]
                dirs = []
                others = []
                for i, j in [(0, 1), (2, 3)] if paired else combinations(range(4), 2):
                    v = next(
                        (x for k, x in enumerate(P) if z >> k & 1 and x[i] != u[i]),
                        None,
                    )
                    if not v:
                        continue
                    p, q = v[j] - u[j], u[i] - v[i]
                    assert (
                        p
                        and q
                        and all(
                            p * (x[i] - u[i]) + q * (x[j] - u[j]) == 0
                            for k, x in enumerate(P)
                            if z >> k & 1
                        )
                    )
                    others.append((i, j, P.index(v)))
                    dirs.append(tuple(p * (k == i) + q * (k == j) for k in range(4)))
                forced += bool(dirs)

                def project(x, h):
                    return sum(i * j for i, j in zip(x, h))

                # Test each forced quotient and simultaneous sums and differences.
                H = dirs + [
                    tuple(i + c * j for i, j in zip(f, g))
                    for f, g in combinations(dirs, 2)
                    for c in (-1, 1)
                ]
                if all(
                    check(
                        [a * project(x, h) for x in A],
                        [project(u, h) - b * project(x, h) for x in B],
                    )
                    for h in H
                ):
                    U = Counter(tuple(a * project(x, h) for h in dirs) for x in A)
                    W = Counter(
                        tuple(project(u, h) - b * project(x, h) for h in dirs)
                        for x in B
                    )
                    if not check(list(U.elements()), list(W.elements())):
                        continue
                    joint += 1
                    if len(dirs) == 2 and not (supports(U, W) and supports(W, U)):
                        if t == 9:
                            polys.update(certificate(A, B, P.index(u), others, U, W))
                        continue
                    passed += 1
                    if witness is None:
                        witness = [Q, dirs]
            rows.append([str(t), count, forced, passed, witness, joint])
        log.append([rel, paired, rows])
    from sympy import Poly, Symbol, interpolate

    var = Symbol("t")
    roots = set()
    for values in polys:
        polynomial = Poly(interpolate(list(enumerate(values[:5])), var), var)
        assert polynomial.eval(9) == values[-1]
        roots.update(Fraction(str(r)) for r in polynomial.ground_roots())
    assert roots <= tests | {0, 1, -1}
    return {
        "rows": log,
        "certificates": sorted(polys),
        "roots": sorted(map(str, roots)),
    }
