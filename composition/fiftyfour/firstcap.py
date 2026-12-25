"""Date the loss of the 4/5 margin with and without the magnitudes of losses."""

from fractions import Fraction
from itertools import combinations

from ..fiftythree._lottery import frac, matrix, solve
from ._risks import pack, test
from ._window import grouped, mask
from .repurchases import strong


def solve_game(labels, D, show):
    import numpy as np
    from scipy.optimize import linprog

    S = matrix(D)
    fit = linprog(
        [0] * 15 + [1],
        A_ub=np.c_[S, -np.ones(len(S))],
        b_ub=np.zeros(len(S)),
        A_eq=[[1] * 15 + [0]],
        b_eq=[1],
        options={
            "primal_feasibility_tolerance": 1e-9,
            "dual_feasibility_tolerance": 1e-9,
        },
    )
    assert fit.success
    if not show:
        return fit.x[-1] <= 0.800000001
    p = np.flatnonzero(fit.x[:-1] > 1e-10).tolist()
    d = np.flatnonzero(fit.ineqlin.marginals < -1e-10).tolist()
    for k in range(max(len(p), len(d)), 16):
        for X in combinations([i for i in range(15) if i not in p], k - len(p)):
            P = sorted(p + list(X))
            more = [
                int(j)
                for j in np.flatnonzero(fit.ineqlin.residual < 1e-8)
                if j not in d
            ]
            for Y in combinations(more, k - len(d)):
                J = sorted(d + list(Y))
                A = [[D[j][1][i] for i in P] for j in J]
                M = solve(A)
                N = solve(list(zip(*A)))
                if not M or not N:
                    continue
                a, q = M
                b, r = N
                if q != r or any(
                    sum(u * D[j][1][i] for j, u in zip(J, b)) < q for i in range(15)
                ):
                    continue
                w = [Fraction(0)] * 15
                for i, u in zip(P, a):
                    w[i] = u
                z = test(D, w)
                if z[1] == frac(q):
                    return [
                        labels,
                        float(q),
                        frac(q),
                        pack(w),
                        [D[j][0] for j in J],
                        pack(b),
                        z[2],
                    ]
    raise AssertionError((labels, p, d))


def run(times, inputs):
    B, _ = grouped(inputs)

    def table(end, binary=False, start=3952):
        T = [(a, r) for a, r in B if start <= a[1] <= end]
        if not binary:
            return T
        names = {}
        for a, r in T:
            names.setdefault(mask(r), a)
        return [
            (names[m], [Fraction((m >> i) & 1) for i in range(15)])
            for m in strong(names)
        ]

    result = []
    for binary in (False, True):
        low, high = 4304, 5712
        while high - low > 32:
            mid = low + (high - low) // 64 * 32
            if solve_game(mid, table(mid, binary), False):
                low = mid
            else:
                high = mid
        A = [solve_game(s, table(s, binary), True) for s in (low, high)]
        assert A[0][1] <= 0.8 < A[1][1]
        A.append(solve_game(5712, table(5712, binary, 5232), True))
        result.append(A)
    return result
