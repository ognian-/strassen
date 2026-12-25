"""Exact rational recovery and certificates for finite tables of losses."""

from fractions import Fraction as Q
from itertools import combinations
from math import gcd, lcm


def solve(C):
    """Solve Cx=1 exactly using integer rows. Null column means singular."""
    n = len(C)
    R = []
    for row in C:
        v = lcm(*(q.denominator for q in row))
        R.append([int(q * v) for q in row] + [v])
    for i in range(n):
        k = next((k for k in range(i, n) if R[k][i]), None)
        if k is None:
            return
        R[k], R[i] = R[i], R[k]
        for j in range(i + 1, n):
            if R[j][i]:
                a, b = R[i][i], R[j][i]
                z = [a * t - b * u for t, u in zip(R[j], R[i])]
                g = gcd(*z)
                if not g:
                    return
                R[j] = [w // g for w in z]
    y = [Q(0)] * n
    for i in reversed(range(n)):
        y[i] = (R[i][n] - sum(r * q for r, q in zip(R[i], y))) / Q(R[i][i])
    if sum(y) <= 0 or min(y) < 0:
        return
    return [q / sum(y) for q in y], 1 / sum(y)


def group(ledger):
    result = []
    individuals = []
    for d, k, t in ledger:
        for i, col in enumerate(zip(*t)):
            a = max(col)
            b = max(1, a - min(col))
            individuals.append(((d, k, i), [Q(a - s, b) for s in col]))
            if i % 16 == 15:
                result.append(
                    (
                        (d, k, i - 15),
                        [sum(c) / 16 for c in zip(*(z[1] for z in individuals[-16:]))],
                    )
                )
    return individuals, result


def frac(q):
    return [str(q.numerator), str(q.denominator)]


def score(y, x, S):
    return sum(y[i] * a for i, a in zip(S, x))


def scan(t, x, S):
    worst, where = max((score(y, x, S), idx) for idx, y in t)
    return [float(worst), where, frac(worst)]


def matrix(G):
    import numpy as np

    return np.array([list(map(float, row)) for _, row in G])


def recover(G, M, S):
    """LP proposes active rows. Compare exact primal and dual in both orders."""
    import numpy as np
    from scipy.optimize import linprog

    r = linprog(
        [0] * len(S) + [1],
        A_ub=np.c_[M[:, S], -np.ones(len(M))],
        b_ub=np.zeros(len(M)),
        A_eq=[[1] * len(S) + [0]],
        b_eq=[1],
        options={
            "primal_feasibility_tolerance": 1e-9,
            "dual_feasibility_tolerance": 1e-9,
        },
    )
    assert r.success
    I = [i for i, x in zip(S, r.x[:-1]) if x > 1e-10]
    J = np.flatnonzero(r.ineqlin.marginals < -1e-10).tolist()
    for k in range(max(len(I), len(J)), len(S) + 1):
        for P in combinations([i for i in S if i not in I], k - len(I)):
            cols = sorted(I + list(P))
            other = [
                int(i) for i in np.flatnonzero(r.ineqlin.residual < 1e-7) if i not in J
            ]
            for U in combinations(other, k - len(J)):
                rows = sorted(J + list(U))
                A = [[G[j][1][i] for i in cols] for j in rows]
                p = solve(A)
                z = solve(list(zip(*A)))
                if not p or not z:
                    continue
                x, q = p
                y, t = z
                if (
                    q == t
                    and min(sum(G[j][1][i] * b for j, b in zip(rows, y)) for i in S)
                    >= q
                    and all(score(u, x, cols) <= q for _, u in G)
                ):
                    return q, cols, rows, x, y
    raise AssertionError((S, I, J))


def certify(G):
    M = matrix(G)
    solutions = []
    for k in (1, 2, 3, len(M[0])):
        opt = None
        count = 0
        for S in combinations(range(len(M[0])), k):
            q, cols, rows, x, y = recover(G, M, S)
            entry = (q, cols, rows, x, y)
            if opt is None or q < opt[0]:
                opt = entry
                count = 0
            count += int(q == opt[0])
        q, cols, rows, x, y = opt
        solutions.append(
            [
                k,
                count,
                cols,
                [G[j][0] for j in rows],
                list(map(frac, x)),
                list(map(frac, y)),
                frac(q),
                float(q),
            ]
        )
    return solutions
