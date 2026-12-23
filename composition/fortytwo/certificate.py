"""A fractional packing of the first-owner inequalities checked in integers."""

from ..thirtyseven.readers import packs
from collections import defaultdict


def inequalities():
    Q = packs()
    A, B, C = [
        {x: i for i, (p, v) in enumerate(g) for x in v[:-1]} for _, g in Q["packs"]
    ]
    keys = {(A.get(x, -1), b, C.get(x, -1)) for x, b in B.items()}
    keys.update(
        (A.get(x, -1), dummy, C.get(x, -1))
        for dummy in (80, 81, 82, 83)
        for x in set(A) | set(C)
    )
    options = sorted({(a, b, k) for a, b, c in keys for k in (-1, c)})
    n = len(options)
    bill = [0] * n + [1] * 83
    rows = []
    for j, N in [(1, 84), (2, 61)]:
        for i in range(N):
            rows.append((1, {k: 1 for k, x in enumerate(options) if x[j] == i}))
    for a in range(83):
        free = {
            i: 1
            for i, (u, v, w) in enumerate(options)
            if u == a and (v >= 80 or w == -1)
        }
        groups = defaultdict(list)
        for i, (u, v, w) in enumerate(options):
            if u == a and v < 80 and w != -1:
                groups[1, v].append(i)
                groups[2, w].append(i)
        for (j, h), indices in groups.items():
            pos = {i: b for i, b in free.items() if options[i][j] != h}
            rows.append((0, {n + a: 1, **pos, **{i: -1 for i in indices}}))
    return bill, rows


def verify(multipliers, scale):
    bill, rows = inequalities()
    residual = [v * scale for v in bill]
    score = 0
    for (rhs, coeff), w in zip(rows, multipliers, strict=True):
        assert rhs or w >= 0
        score += rhs * w
        for i, z in coeff.items():
            residual[i] -= z * w
    return score + sum(min(z, 0) for z in residual)


def run(times, inputs):
    import highspy as hi

    bill, rows = inequalities()
    h = hi.Highs()
    h.silent()
    h.setOptionValue("threads", 1)
    x = [h.addVariable(ub=1, obj=b) for b in bill]
    for rhs, coeff in rows:
        lhs = sum(c * x[i] for i, c in coeff.items())
        h.addConstr(lhs == rhs if rhs else lhs >= 0)
    h.run()
    assert h.getModelStatus() == hi.HighsModelStatus.kOptimal
    from fractions import Fraction
    from math import lcm

    solution = h.getSolution()
    scale = lcm(
        *(
            Fraction(v).limit_denominator(10000).denominator
            for v in [*solution.row_dual, *solution.col_value]
        )
    )
    primal = [round(v * scale) for v in solution.col_value]
    assert all(0 <= v <= scale for v in primal)
    for rhs, coeff in rows:
        lhs = sum(v * primal[i] for i, v in coeff.items())
        assert lhs == scale if rhs else lhs >= 0
    weights = [round(scale * z) for z in h.getSolution().row_dual]
    assert sum(a * b for a, b in zip(primal, bill)) == verify(weights, scale)
    return dict(primal=primal, bound=verify(weights, scale), scale=scale, dual=weights)
