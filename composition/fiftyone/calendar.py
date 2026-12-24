"""Variable openings on exact occupancies. Audit joint nesting separately."""

from itertools import combinations, product

from ..fortysix.compiler import model, plan
from .common import old, past


def solve(slots, levels, fee):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import coo_matrix

    # Eliminate flow arcs on the common pool. New units enter each lane at its price.
    c = []
    a = []
    b = []
    v = []
    lo = []
    hi = []

    def var(price=0):
        c.append(price)
        return len(c) - 1

    def add(row, x, y):
        for i, k in row.items():
            a.append(len(lo))
            b.append(i)
            v.append(k)
        lo.append(x)
        hi.append(y)

    X = {}
    for l in range(levels):
        for i, (n, A) in enumerate(slots):
            active = {}
            for j in sorted(A):
                y = X[l, i, j] = var()
                active[y] = 1
                expr = {y: -1, var(fee(i, j)): 1}
                if (l, i - 1, j) in X:
                    expr[X[l, i - 1, j]] = 1
                add(expr, 0, np.inf)
                if l:
                    add({X[l - 1, i, j]: 1, y: -1}, 0, np.inf)
            add(active, max(n - l, 0), max(n - l, 0))
    if not c:
        return [0, []]
    A = coo_matrix((v, (a, b)), shape=(len(lo), len(c)))
    opt = milp(
        c,
        integrality=int(levels > 1),
        bounds=Bounds(0, 1),
        constraints=LinearConstraint(A, lo, hi),
        options={"mip_rel_gap": 0},
    )
    assert opt.success and max(abs(round(x) - x) for x in opt.x) < 1e-6
    P = []
    cost = 0
    for l in range(levels):
        row = []
        prev = 0
        for i, (n, C) in enumerate(slots):
            z = sum(j for j in C if opt.x[X[l, i, j]] > 0.5)
            assert z.bit_count() == max(n - l, 0) and (not l or not z & ~P[-1][i])
            cost += sum(fee(i, j) for j in C if j & z & ~prev)
            row.append(z)
            prev = z
        P.append(row)
    assert round(opt.fun) == cost
    return [cost, P]


def run(times, inputs):
    from random import Random

    rng = Random(51)
    trials = []

    def fee(i, j):
        return 1 + (j.bit_length() + 2 * i) % 5

    def compare(slots, fee=fee):
        low = solve(slots, 1, fee)
        high = solve([(max(n - 1, 0), A) for n, A in slots], 1, fee)
        joint = solve(slots, 2, fee)
        return [low[0] + high[0], joint[0], low[1], high[1], joint[1]]

    examples = []
    for _ in range(120):
        slots = []
        for i in range(5):
            A = {j for j in (1, 2, 4, 8) if rng.randrange(4)}
            slots.append((rng.randrange(len(A) + 1), A))

        def brute(n, slots=slots):
            dp = {(0,) * n: 0}
            for i, (w, A) in enumerate(slots):
                opts = [
                    list(map(sum, combinations(A, max(0, w - l)))) for l in range(n)
                ]
                dp = {
                    v: min(
                        c
                        + sum(fee(i, j) for j in A for x, y in zip(v, q) if j & x & ~y)
                        for q, c in dp.items()
                    )
                    for v in product(*opts)
                    if n == 1 or not v[1] & ~v[0]
                }
            return min(dp.values())

        vals = compare(slots)
        assert brute(1) == solve(slots, 1, fee)[0] and brute(2) == vals[1]
        trials.append(vals[1] - vals[0])
        if trials[-1] and not examples:
            examples.append([[[n, sorted(A)] for n, A in slots], vals])
    cases = []
    for j, d in old("spells")["controls"]:
        p = plan(past(45, "third")["cases"][j][1:])
        for cap in ("12", "13"):
            if cap not in d:
                continue
            ops, m, _, users = model(p, 0)
            slots = []
            for i in [*d[cap][3], 0]:
                V = {b for b, r in users.items() if not b & m and r & (m | 1)}
                slots.append(
                    (max(0, len(V) - int(cap)), {b for b in V if not b & ops.get(i, 0)})
                )
                if i:
                    m ^= 1 << i
            cases.append([j, cap, compare(slots)])
    dates = [
        (n, {1 << j for j in g})
        for n, g in [(1, [3, 1, 2]), (1, [1, 0]), (2, [0, 2, 1]), (1, [2, 3])]
    ]
    prices = [[9, 1, 5, 7], [1, 7, 3, 6], [3, 8, 4, 1], [2, 3, 9, 5]]
    z = compare(dates, lambda i, j: prices[i][j.bit_length() - 1])
    assert z[1] > z[0]
    return {
        "counter": [prices, z],
        "trials": trials,
        "examples": examples,
        "cases": cases,
    }
