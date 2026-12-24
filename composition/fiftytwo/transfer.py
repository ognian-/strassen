"""Activation classes, common Hall tests and arithmetic normalization."""

from itertools import combinations

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from .common import old


def fees(k, t, same):
    # The first k-1 sites are compulsory, each for a separate client.
    # Losing one of them releases enough credit for two fillers.
    r = k - 1
    d = t - int(same and r > 0)
    if d < 2:
        return
    q = range(r + d)
    bills = [[3] * r + [1 + (j == i) for j in range(d)] for i in range(d)]
    cap = 3 * r + 1
    clients = [(None, i, cap) for i in range(d)]
    if same and r:
        bills.append([1] * len(q))
    clients.extend((i, d if same else 0, k if same else cap + 1) for i in range(r))
    assert len(bills) == t

    def permit(omit):
        return next(
            (
                P
                for P in combinations(q, k)
                if all(
                    (x is None or x in P) and sum(bills[j][i] for i in P) <= budget
                    for a, (x, j, budget) in enumerate(clients)
                    if a != omit
                )
            ),
            None,
        )

    assert permit(-1) is None
    possible = [permit(j) for j in range(len(clients))]
    assert all(possible)
    return [k, t, same, len(clients), possible]


def roles(k, r):
    fixed = [3 << (2 * i) for i in range(k)]
    full = (1 << (2 * k)) - 1
    demand = [1] * k + [r + 1]
    if k > r + 1:
        demand.append(k - r - 1)
    assert sum(demand) == 2 * k
    fail = []
    for S in combinations(range(k), r):
        moving = sum(fixed[i] for i in S)
        masks = [*fixed, moving, *([full] if k > r + 1 else [])]
        deficits = []
        for j in range(1, len(masks) + 1):
            for Z in combinations(range(len(masks)), j):
                g = 0
                for i in Z:
                    g |= masks[i]
                if g.bit_count() < sum(demand[i] for i in Z):
                    deficits.append(Z)
        assert deficits == [(*S, k)]
        fail.append(S)
    return [k, r, len(fail), sum(S[-1] - S[0] + 1 == r for S in fail)]


def block():
    Q = sp.Matrix([[1, 0], [0, 1], [-1, -1]])
    E = list(combinations(range(3), 2))
    E += [(i, i) for i in range(3)]

    def corner(i, j):
        J = sp.zeros(3)
        J[i, j] = J[j, i] = 1
        H = Q.T * J * Q
        return [H[0, 0], H[0, 1], H[1, 1]]

    R = sp.Matrix([corner(i, j) for i, j in E]).T
    assert R.tolist() == old("transfer")["kernel"]["corner"]

    def form(v):
        x, y = v
        return x * x, x * y, y * y

    C = sp.Matrix([form(Q.row(i) - Q.row(j)) for i, j in E[:3]])

    def smith(A):
        return [abs(int(x)) for x in smith_normal_form(A, domain=sp.ZZ).diagonal()]

    assert smith(R) == [1, 1, 1]
    rows = []
    for U in (C, C * sp.diag(1, 2, 1)):
        assert smith(U) == smith(U * R)
        # Keep the original three, add one or more measurements.
        # Rank over the rationals already suffices. A unit span mod 2
        # and mod 3 is equivalent to integral recovery here.
        charges = []
        for p in (2, 3, 6):

            def good(z, p=p, U=U):
                W = U.col_join(sp.eye(3)[list(z), :])
                from math import gcd

                return gcd(p, smith(W)[-1]) == 1

            aug = next(
                A
                for k in range(4)
                if (A := [z for z in combinations(range(3), k) if good(z)])
            )
            charges.append([p, aug])
        # Mixed panels with erasures and all six independent raw readings.
        full = sp.eye(6).col_join(U * R).col_join(R)

        def supports(indices, p, full=full):
            # Integral membership of all three target rows localized at p.
            from math import prod

            A = full[list(indices), :]
            B = A.col_join(R)
            x = [u for u in smith(A) if u]
            y = [u for u in smith(B) if u]
            if len(x) != len(y):
                return False
            index = prod(x) // prod(y)
            return index == 1 if p == 0 else index % p != 0

        from functools import cache

        test = cache(supports)
        frontier = []
        for p in (0, 2, 3, 5):
            for e in (0, 1, 2):
                sols = []
                for k in range(3 + e, 13):
                    for P in combinations(range(12), k):
                        if all(test(V, p) for V in combinations(P, k - e)):
                            sols.append(P)
                    if sols:
                        break
                frontier.append([p, e, len(sols), sols[:2]])
        rows.append(
            [[list(map(int, r)) for r in U.tolist()], smith(U), charges, frontier]
        )
    return rows


def run(times, inputs):
    return {
        "block": block(),
        "fees": [
            v
            for k in range(1, 7)
            for t in range(2, 7)
            for same in (False, True)
            if (v := fees(k, t, same))
        ],
        "halls": [roles(k, r) for k in range(2, 10) for r in range(1, k)],
    }
