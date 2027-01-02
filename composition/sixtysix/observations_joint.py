"""One physical omission before and after the late menu selection."""

from functools import reduce
from itertools import combinations, product
from operator import or_

from pysat.solvers import Cadical195

from ..fiftynine._triangle import G
from ..sixtyfive.observations_damage import (
    ALL,
    box,
    check,
    history,
    nonzero,
    past,
    physical,
    unique,
)
from ..sixtyfour.observations_fortynine import menus, test
from ..sixtyfour.observations_replay import children, cnf, rights
from ._write import emit

EXTRA = [
    [
        [23, 26, 45, 54, 59],
        [22, 24, 45, 47, 52, 58],
        [20, 29, 35, 43, 57, 60],
        [5, 16, 31, 37, 48, 63],
        [12, 29, 35, 49],
        [3, 23, 33, 47, 50, 53],
        [6, 11, 14, 34, 40, 44, 60],
        [8, 13, 22, 41, 44],
        [5, 15, 39, 45],
    ],
    [
        [22, 27, 45, 55, 58],
        [21, 31, 39, 46, 57, 59],
        [24, 31, 32, 43, 53, 61],
        [5, 19, 28, 37, 48, 63],
        [15, 29, 35, 49],
        [13, 23, 33, 47, 51, 57],
        [2, 6, 11, 34, 40, 44, 60],
        [1, 8, 9, 22, 47],
        [15, 39, 42, 46],
    ],
]
FROZEN = [
    0,
    [
        21,
        22,
        27,
        45,
        46,
        55,
        57,
        58,
        85,
        93,
        95,
        103,
        106,
        107,
        117,
        119,
        123,
        126,
        146,
        149,
        154,
        171,
        173,
        175,
        181,
        182,
        189,
        191,
        210,
        215,
        217,
        220,
        232,
        234,
        238,
        239,
        242,
        249,
        251,
        255,
        266,
        269,
        278,
        295,
        298,
        299,
        301,
        310,
        311,
        315,
        324,
        332,
        335,
        347,
        355,
        359,
        364,
        373,
        379,
        389,
        392,
        399,
        415,
        420,
        424,
        428,
        438,
        439,
        444,
        448,
        462,
        479,
        480,
        482,
        485,
        494,
        509,
        511,
        513,
        515,
        530,
        537,
        540,
        547,
        549,
        557,
        560,
        562,
    ],
]


def triples(p, U, m):
    W = menus(p, U, m)
    visits = [0] * 64
    for i, w in enumerate(W):
        for t in nonzero(w):
            visits[t] |= 1 << i
    D = {}
    for r in nonzero(box(p) & ~U):
        h = 0
        for t, F in enumerate(children(p)):
            if F >> r & 1:
                h |= visits[t]
        if h and h != (1 << len(W)) - 1:
            D[r] = h
    return (
        (x, y, z)
        for x, y, z in combinations(D, 3)
        if D[x] & D[y] and D[x] & D[z] and D[y] & D[z] and not D[x] & D[y] & D[z]
    )


def trial(T, D, B, flag):
    Q = cnf(T, B, D=D)
    U = unique(T)
    use = [
        rights(p, m, U & box(p))[0] if B[j] == m else range(64)
        for j, (p, m) in enumerate(zip(T, D, strict=True))
    ]
    hits = [0] * 729
    for i, p in enumerate(T):
        for v in use[i]:
            for r in nonzero(children(p)[v]):
                hits[r] |= 1 << (64 * i + v)
    H = []
    for i, p in enumerate(T):
        if B[i] > D[i] and flag:
            outside = ~(((1 << 64) - 1) << (64 * i))
            F = {
                outside & (hits[x] | hits[y] | hits[z])
                for x, y, z in triples(p, U, D[i])
            }
            S = sorted(F, key=lambda m: (m.bit_count(), m))
            Q.extend([v + 1 for v in nonzero(t)] for t in S)
            H.append([len(F), len(S)])
    with Cadical195(bootstrap_with=Q) as g:
        g.conf_budget(16000)
        a = g.solve_limited()
        K = set(g.get_model()) if a else set()
    W = []
    if a:
        R = [[v for v in use[j] if 64 * j + v + 1 in K] for j in range(9)]
        assert list(map(len, R)) == B
        cover = [reduce(or_, [children(p)[v] for v in R[j]]) for j, p in enumerate(T)]
        assert reduce(or_, cover) == (1 << 729) - 1
        W.append(R)
        for i, p in enumerate(T):
            if B[i] > D[i]:
                needs = ((1 << 729) - 1) & ~U & ~reduce(or_, cover[:i] + cover[i + 1 :])
                W.append([i, test(p, U, D[i], R[i], needs)])
    return [a, len(Q), H, W]


def run():
    D = past(59, "nine")["other"]
    P = past(64, "observations_duties")["records"]
    W0 = (
        [R for j, _, B, a, _, R in P if j == 125 and a]
        + [
            R[0]
            for i, j, B, a, c, n, H, R in past(65, "observations_routes")
            if j == 125 and c
        ]
        + EXTRA
    )
    S = [set(physical(D[125], R)[2]) for R in W0]
    H = history()

    def verify(K, minval):
        assert len(set(K)) == len(K) and reduce(or_, map(box, K)) == ALL
        if minval > 1:
            assert not unique(K)
        z = check(K, H)
        assert z[0][0] >= minval
        return z

    L = next(
        I
        for k in range(1, len(S) + 1)
        for I in combinations(range(len(S)), k)
        if not set.intersection(*(S[i] for i in I))
    )
    menu = [[W0[i], verify(sorted(S[i]), 1)] for i in L]
    assert all(len(S[i]) == 49 for i in L)
    a, R = FROZEN
    T, C, _ = physical(D[a], [])
    K = [C[t // 64][t % 64] for t in R]
    private = []
    for p, B in zip(T, C, strict=True):
        U = box(p) & unique(T)
        private.append([U.bit_count(), max((U & box(t)).bit_count() for t in B)])
    fixed = [private, verify(K, 2)]
    P0, _, K0 = physical(D[34], next(R for j, _, B, a, _, R in P if j == 34 and a))

    def move(L, I):
        return [tuple(G[i][x] for x, i in zip(t, I, strict=True)) for t in L]

    J = next(
        I
        for I in product(range(6), repeat=3)
        if not S[L[0]].intersection(move(K0, I))
        and set(move(P0, I)) != set(map(tuple, D[125][1]))
    )
    disjoint = [J, move(P0, J), move(K0, J), verify(move(K0, J), 1)]
    trials = []
    for i in [22, 68]:
        j, _, B, a, _, _ = P[i]
        T = tuple(map(tuple, D[j][1]))
        z = trial(T, D[j][2], B, a)
        trials.append([i, z, verify(physical(D[j], z[-1][0])[2], 1) if z[0] else None])
    return {
        "index": L,
        "menu": menu,
        "fixed": fixed,
        "disjoint": disjoint,
        "trials": trials,
        "control": past(65, "observations_budgets")["reference"],
    }


if __name__ == "__main__":
    emit(run)
