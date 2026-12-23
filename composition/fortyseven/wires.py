"""Simultaneous quotient matches followed by multiplicity bounds."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import prod

from ..fortyfive.incidences import cells, matching
from .common import get


def check(a, b):
    # A compression of an eight-dimensional diagonal to dimension
    # seven changes nullity by at most one at each scalar.
    A, B = Counter(a), Counter(b)
    return max(abs(A[x] - B[x]) for x in A.keys() | B.keys()) <= 2


def run(times, inputs):
    log = []
    for rel, m, paired, _, excluded in get("wires"):
        if excluded:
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
            count = forced = passed = 0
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
                    passed += 1
                    if witness is None:
                        witness = [Q, dirs]
            rows.append([str(t), count, forced, passed, witness])
        log.append([rel, paired, rows])
    return log
