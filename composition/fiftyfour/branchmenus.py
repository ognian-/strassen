"""Advance menus, prescribed tap sets and erasures of top-digit readings."""

from collections import Counter
from itertools import combinations, permutations
from math import comb, prod

from ..liv_pilot.branches import reduce_rows
from ._branchorder import (
    assignments,
    coverage,
    orbit,
    select,
    shapes,
    slots,
    solve_menu,
    tariff,
)


def bare(m):
    # Minimum supports omit pairs. Three omissions of the same
    # position would lose one of the quotient directions.
    v = range(m)
    degrees = []
    untested = 0
    for g in combinations(combinations(v, 2), m):
        if any(sum(x in t for t in g) > 2 for x in v):
            untested += 1
            continue
        degrees.append(g)
    assert untested + len(degrees) == comb(comb(m, 2), m)
    # Three disjoint pairs, if present, can be labelled by three
    # disjoint pairs of slopes of equal sum. Otherwise every
    # triple has two adjacent edges and cannot fail the rank test.
    successes = []
    for g in degrees:
        p = next((w for w in combinations(g, 3) if len(set().union(*w)) == 6), None)
        if p:
            a = dict(zip([i for t in p for i in t], (0, 5, 1, 4, 2, 3)))
            assert (
                len(
                    reduce_rows(
                        [(1, (-a[i] - a[j]) % 7, a[i] * a[j] % 7) for i, j in p], 7
                    )
                )
                < 3
            )
        else:
            assert m == 6
            successes.append(g)
            # Even without the classification, directly test all 720 assignments
            # on these ten diagrams through the actual two-root polynomials.
            for a in permutations(v):
                for H in combinations(g, 3):
                    x, y, z = [(a[i] + a[j], a[i] * a[j]) for i, j in H]
                    assert (
                        (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0])
                    ) % 7
    return {
        "m": m,
        "sets": untested + len(degrees),
        "two_regular": len(degrees),
        "universal": successes,
    }


def audit(menu):
    # Unnormalize the label permutations and recover physical weights.
    used = Counter()
    for a in assignments(7):
        for j, (s, p) in enumerate(menu):
            A = tuple(a[i] for i in p)
            U = select(s, A)
            if U is None:
                continue
            edges, ones, n = slots(s)
            omit = edges + [(t,) for t in ones] + [()] * n
            W = [pow(prod(x - y for y in A if y != x), -1, 7) for x in A]
            rows = []
            for (u, v, w), H in zip(U, omit, strict=True):
                t = [y * (u + v * x + w * x * x) % 7 for x, y in zip(A, W)]
                assert all(not t[i] for i in H)
                assert all(
                    sum(x**k * y for x, y in zip(A, t)) % 7 == 0 for k in range(4)
                )
                rows.append(t[4:])
            assert all(len(reduce_rows(b, 7)) == 3 for b in combinations(rows, 3))
            used[j] += 1
            break
        else:
            raise AssertionError(a)
    return sorted(used.items())


def price():
    # Keep every component type. Coverage alone matters for covering
    # the normalized assignments with arbitrary permutations of a type.
    rows = []
    for s in shapes(7):
        c = tariff(s)
        if 0 <= c <= 4 and (c <= 2 or slots(s)[-1] == 0):
            rows.append((c, s, coverage(s)))
    best = []
    for cap in (6, 7):
        for t in range(5):
            profiles = {
                x: s for c, s, x in rows if c <= t and (cap == 7 or slots(s)[-1] == 0)
            }
            b = max(profiles, key=int.bit_count)
            maximum = b.bit_count()
            first = (119 + maximum) // maximum
            cuts = []
            k = first
            while True:
                # A cover of this size made of the largest type is sufficient.
                if k == 120:
                    answer = [(profiles[b], p) for p in orbit(b).values()]
                    assert len(answer) == 120
                else:
                    answer, _ = solve_menu({b: profiles[b]}, k)
                if answer is not None:
                    break
                if k == 2:
                    # Fix a smaller entry up to permutation, then relabel
                    # the larger one. Check every possible pair, including ties.
                    pairs = []
                    for x in profiles:
                        if x.bit_count() < 60:
                            continue
                        group = orbit(x)
                        for y in profiles:
                            if (
                                y.bit_count() <= x.bit_count()
                                and y.bit_count() + x.bit_count() >= 120
                            ):
                                pairs.append(max((z | y).bit_count() for z in group))
                    assert max(pairs) < 120
                    cuts.append([k, len(pairs), max(pairs)])
                else:
                    answer, visits = solve_menu(profiles, k)
                    if answer is not None:
                        break
                    cuts.append([k, *visits])
                k += 1
            if (cap, t) == (7, 2):
                assert k == 1
            used = audit(answer)
            assert len(answer) == k == len(used)
            # At size 120 choose the displayed order by normalization.
            # The first order is used precisely on one normalized assignment.
            best.append(
                {
                    "peak": cap,
                    "extra": t,
                    "most": maximum,
                    "menu": k,
                    "failed": cuts,
                    "layouts": answer,
                    "use": used,
                }
            )
            if k == 1:
                break
    return [[c, s, b.bit_count()] for c, s, b in rows], best


def word(q, d, a, z):
    # Direct bivariate divided difference, including the derivative at z.
    A, B = a[:d], a[d : 2 * d]

    def f(X, u):
        return prod(u - x for x in X)

    def g(X, u):
        return sum(prod(u - x for x in Y) for Y in combinations(X, d - 1))

    u, v = f(A, z), f(B, z)
    return [
        (u * f(B, x) - v * f(A, x)) * pow(x - z, -1, q) % q
        if x != z
        else (u * g(B, z) - v * g(A, z)) % q
        for x in a
    ]


def bases():
    rows = []
    for q in (7, 11, 13):
        for m in range(5, min(12, q) + 1):
            for d in range(1, m // 2 + 1):
                if m - d - 1 < 2:
                    continue
                a = list(range(m))
                D = [pow(prod(x - y for y in a if y != x), -1, q) for x in a]
                w = [word(q, d, a, z) for z in a]
                assert all(sum(x != 0 for x in b) == m - d + 1 for b in w[: 2 * d])
                for b in w:
                    assert all(
                        sum(x**i * y * t for x, y, t in zip(a, b, D)) % q == 0
                        for i in range(m - d)
                    )
                assert all(
                    len(reduce_rows([b[:d] for b in v], q)) == d
                    for v in combinations(w, d)
                )
                rows.append([q, m, d, comb(m, d), [sum(x != 0 for x in b) for b in w]])
    return rows


def run(times, inputs):
    panel = [bare(m) for m in (6, 7)]
    records, best = price()
    rows = bases()
    return {
        "minimum": panel,
        "type_columns": "extra omitted_components normalized_successes",
        "types": records,
        "prices": best,
        "basis_columns": "q m d sets weights",
        "bases": rows,
        "basis_minors": sum(t[3] for t in rows),
    }
