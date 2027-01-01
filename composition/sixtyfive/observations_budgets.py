"""Paid owners versus a declared missing child. Ordinary and exceptional allocations."""

from itertools import combinations as choose

from pysat.solvers import Cadical195

from ..fiftynine.nine import TARIFF, local
from ..sixtyfour.observations_replay import box, children, cnf, past, unique
from ._write import emit
from .observations_damage import physical

BILLS = [
    [
        186,
        0,
        [
            [4, 5000],
            [5, 5000],
            [9, 10000],
            [10, 10000],
            [38, 5000],
            [45, 10000],
            [46, 10000],
            [108, 5000],
            [109, 5000],
            [126, 5000],
            [127, 5000],
            [170, 10000],
            [171, 10000],
            [172, 10000],
            [198, 5000],
            [199, 5000],
            [207, 5000],
            [208, 5000],
            [252, 5000],
            [253, 5000],
            [272, 5000],
            [327, 10000],
            [342, 5000],
            [343, 5000],
            [353, 5000],
            [405, 10000],
            [406, 5000],
            [414, 5000],
            [423, 5000],
            [460, 5000],
            [469, 5000],
            [478, 5000],
        ],
    ],
    [
        188,
        0,
        [
            [0, 7500],
            [1, 7500],
            [4, 2500],
            [5, 2500],
            [9, 10000],
            [10, 10000],
            [18, 7500],
            [19, 7500],
            [29, 2500],
            [38, 2500],
            [45, 10000],
            [46, 10000],
            [81, 7500],
            [82, 7500],
            [99, 7500],
            [100, 7500],
            [108, 5000],
            [109, 5000],
            [126, 5000],
            [127, 5000],
            [162, 7500],
            [163, 7500],
            [170, 2500],
            [171, 10000],
            [172, 10000],
            [198, 5000],
            [199, 5000],
            [207, 5000],
            [208, 5000],
            [245, 2500],
            [252, 5000],
            [253, 5000],
            [272, 2500],
            [281, 2500],
            [326, 2500],
            [327, 2500],
            [342, 5000],
            [343, 5000],
            [353, 2500],
            [362, 2500],
            [405, 10000],
            [406, 5000],
            [414, 5000],
            [423, 5000],
            [460, 5000],
            [469, 5000],
            [478, 5000],
        ],
    ],
]


def adaptive(T):
    stock = T["other"][34]
    W = [
        physical(stock, R)[2]
        for j, _, _, a, _, R in past(64, "observations_duties")["records"]
        if j == 34 and a
    ]
    W += [
        physical(stock, M[0])[2]
        for _, j, _, _, c, _, _, M in past(65, "observations_routes")
        if j == 34 and c
    ]
    P = physical(stock, [[]] * 9)[1]
    result = []
    for x in sorted(set.intersection(*map(set, W))):
        best = []
        costs = []
        for i, K in enumerate(W):
            U = unique(K) & box(x)
            D = {box(t) & U: t for L in P for t in L if t != x}
            if U in D:
                costs.append(1)
            else:
                Y = next(([D[a], D[b]] for a, b in choose(D, 2) if a | b == U), None)
                costs.append(2 if Y else 3)
                if Y and not best:
                    best = [i, Y]
        assert best
        result.append([x, costs, best])
    return {"menus": W, "failed": result}


def check(T, P):
    ans = []
    for j, d, items in BILLS:
        assert not d
        _, parents, D, _ = T["other"][j]
        _, k, _, q = P["regular"][j]
        B = q[4]
        assert k == sum(D) and sum(B) == 49
        prices = {r: w // 2500 for r, w in items}
        caps = [
            max(
                sum(w for r, w in prices.items() if x >> r & 1)
                for x in children(tuple(p))
            )
            for p in parents
        ]
        upper = sum(b * c for b, c in zip(B, caps, strict=True))
        assert upper < sum(prices.values())
        ans.append([j, B, caps, upper, sum(prices.values()), sorted(prices.items())])
    return ans


def special(T, P):
    A = tuple(map(tuple, T["difficult"]["parents"]))
    U = unique(A)
    out = []
    for j, (a, q) in enumerate(P["difficult"][:6]):
        X = [U & box(t) for t in A]
        for k, i in zip(TARIFF[48], a, strict=True):
            X[i] |= 1 << k
        D = [local(t, x) for t, x in zip(A, X, strict=True)]
        B = q[4]
        assert sum(B) == 49 and all(b >= d for b, d in zip(B, D, strict=True))
        Q = cnf(A, B, X, D)
        with Cadical195(bootstrap_with=Q) as s:
            s.conf_budget(5500)
            vote = s.solve_limited()
            assert vote is not True
        out.append([j, D, B, len(Q), vote])
    return out


def run():
    T = past(59, "nine")
    P = past(61, "observations_triangles")
    X = past(64, "observations_cross")
    controls = [X["corner"]["forced"], X["fourth"]["menus"][-4:], X["fourth"]["sender"]]
    return {
        "loss": adaptive(T),
        "ordinary": check(T, P),
        "premium": special(T, P),
        "reference": controls,
    }


if __name__ == "__main__":
    emit(run)
