"""Physical lost children before and after the late menu is selected."""

from collections import Counter
from functools import reduce
from itertools import combinations, product
from operator import or_

from ..fiftynine._triangle import eligible
from ..sixtyfour.observations_fortynine import check, history, menus, replay
from ..sixtyfour.observations_replay import box, nonzero, past, unique
from ._write import emit

ALL = (1 << 729) - 1
PRICES = [
    [0, 1],
    [1, 2],
    [3, 1],
    [4, 1],
    [10, 8],
    [11, 8],
    [12, 4],
    [13, 4],
    [19, 8],
    [20, 8],
    [21, 4],
    [22, 4],
    [27, 1],
    [28, 2],
    [29, 4],
    [30, 1],
    [31, 1],
    [36, 1],
    [37, 2],
    [38, 4],
    [39, 1],
    [40, 1],
    [81, 8],
    [83, 8],
    [84, 4],
    [86, 4],
    [104, 8],
    [108, 8],
    [109, 4],
    [118, 4],
    [126, 8],
    [130, 8],
    [162, 8],
    [164, 8],
    [165, 4],
    [167, 4],
    [176, 8],
    [185, 8],
    [189, 8],
    [190, 4],
    [199, 4],
    [207, 8],
    [211, 8],
    [243, 1],
    [244, 2],
    [245, 4],
    [246, 1],
    [247, 1],
    [252, 4],
    [253, 8],
    [254, 8],
    [261, 4],
    [267, 8],
    [270, 1],
    [271, 2],
    [273, 1],
    [274, 1],
    [279, 1],
    [280, 2],
    [282, 1],
    [283, 1],
    [324, 1],
    [325, 2],
    [326, 4],
    [327, 1],
    [328, 1],
    [333, 4],
    [342, 4],
    [351, 1],
    [352, 2],
    [354, 1],
    [355, 1],
    [360, 1],
    [361, 2],
    [363, 1],
    [364, 1],
    [415, 8],
    [416, 8],
    [419, 8],
    [424, 8],
    [425, 8],
    [428, 8],
    [452, 8],
    [508, 8],
    [515, 8],
    [543, 8],
]
PURCHASE = [
    [7, 11, 28],
    [7, 44, 11],
    [11, 11, 14],
    [11, 11, 19],
    [11, 11, 44],
    [11, 13, 11],
    [11, 14, 11],
    [11, 19, 11],
    [11, 19, 28],
    [11, 28, 7],
    [11, 28, 35],
    [11, 35, 35],
    [11, 44, 19],
    [13, 11, 11],
    [13, 14, 35],
    [13, 19, 19],
    [13, 19, 22],
    [13, 22, 26],
    [13, 41, 19],
    [13, 41, 22],
    [13, 44, 41],
    [14, 11, 25],
    [14, 14, 41],
    [14, 19, 13],
    [14, 19, 26],
    [14, 22, 26],
    [14, 28, 37],
    [14, 35, 41],
    [14, 41, 19],
    [14, 41, 22],
    [14, 44, 41],
    [14, 50, 19],
    [19, 11, 11],
    [19, 13, 19],
    [19, 14, 11],
    [19, 14, 35],
    [19, 14, 44],
    [19, 19, 11],
    [19, 19, 13],
    [19, 19, 35],
    [19, 28, 28],
    [19, 28, 44],
    [19, 35, 28],
    [19, 35, 44],
    [19, 44, 11],
    [19, 44, 28],
    [19, 44, 44],
    [22, 14, 14],
    [26, 13, 14],
    [26, 28, 14],
    [26, 44, 13],
    [28, 11, 11],
    [28, 11, 13],
    [28, 13, 35],
    [28, 14, 35],
    [28, 19, 11],
    [28, 19, 22],
    [28, 19, 50],
    [28, 26, 19],
    [28, 41, 26],
    [28, 42, 50],
    [28, 44, 41],
    [35, 11, 28],
    [35, 11, 35],
    [35, 19, 28],
    [35, 19, 44],
    [35, 28, 19],
    [35, 35, 13],
    [35, 35, 19],
    [35, 44, 35],
    [41, 13, 13],
    [41, 13, 28],
    [41, 14, 13],
    [41, 14, 28],
    [41, 28, 13],
    [41, 28, 28],
    [41, 44, 14],
    [42, 44, 44],
    [44, 7, 11],
    [44, 14, 35],
    [44, 19, 13],
    [44, 19, 26],
    [44, 19, 41],
    [44, 19, 50],
    [44, 22, 19],
    [44, 35, 13],
    [44, 35, 41],
    [44, 41, 26],
    [44, 42, 50],
    [44, 44, 35],
    [50, 13, 44],
    [50, 14, 14],
    [50, 44, 14],
]


def physical(stock, R):
    T = tuple(map(tuple, stock[1]))
    P = [list(product(*(eligible[v] for v in p))) for p in T]
    return T, P, [P[i][v] for i, row in enumerate(R) for v in row]


def repair(C, K):
    H = [box(x) for x in K]
    R = unique(K)
    gaps = []
    for i, w in enumerate(K):
        Z = R & H[i]
        candidates = {}
        for t in C:
            if t != w and Z & box(t):
                candidates[Z & box(t)] = t
        if Z in candidates:
            A = [candidates[Z]]
        else:
            A = next(
                (
                    [candidates[u], candidates[v]]
                    for u, v in combinations(candidates, 2)
                    if u | v == Z
                ),
                None,
            )
            if A is None:
                A = next(
                    [candidates[u], candidates[v], candidates[x]]
                    for u, v, x in combinations(candidates, 3)
                    if u | v | x == Z
                )
        assert (
            not set(A) & set(K)
            and reduce(or_, [box(x) for x in [*A, *K[:i], *K[i + 1 :]]]) == ALL
        )
        gaps.append([w, Z.bit_count(), A])
    return [sorted(Counter(len(A) for _, _, A in gaps).items()), gaps]


def run():
    T = past(59, "nine")["other"]
    j, _, _, _, _, R = next(
        z for z in past(64, "observations_duties")["records"] if z[3]
    )
    assert j == 34
    H = history()
    _, P, K = physical(T[j], R)
    C = sorted({x for p in P for x in p})
    controls = repair(C, K)
    I = [tuple(x) for x in PURCHASE]
    assert set(I) <= set(C) and len(set(I)) == 93
    counts = Counter(sum(box(t) >> a & 1 for t in I) for a in range(729))
    assert counts[0] == counts[1] == 0
    dual = [dict(PRICES).get(i, 0) for i in range(729)]
    assert sum(dual) == 365 and all(
        sum(dual[t] for t in nonzero(box(x))) <= 8 for x in C
    )
    P34 = tuple(map(tuple, T[j][1]))
    U = unique(P34)
    assert all(U >> r & 1 for r, _ in PRICES)
    upper = [sum(dual[r] for r in nonzero(U & box(p))) for p in P34]
    assert upper == [27, 42, 48, 48, 40, 48, 32, 48, 32]
    X = {81 * u + 9 * v + w for u, v, w in product((0, 3, 4), repeat=3)}
    assert {r for r in X if dual[r]} == X
    assert all(len({r // 81 for r in X if box(t) >> r & 1}) <= 2 for t in P[0])
    J = check(I, H)
    assert min(x for x, _ in J) >= 2
    new = []
    for i, j, B, a, c, n, Q, W in past(65, "observations_routes"):
        if not c:
            continue
        L, P, K = physical(T[j], W[0])
        assert len(set(K)) == 49
        s, claims = W[1]
        A, _, _ = claims[2][:3]
        aux = []
        if claims[2][2] == 0:
            U = unique(L)
            R = ALL & ~U
            for k, row in enumerate(W[0]):
                if k != s:
                    R &= ~reduce(or_, [box(P[k][z]) for z in row])
            minimum = menus(L[s], U, T[j][2][s])
            offers = [
                reduce(or_, [box(P[s][z]) for z in nonzero(Z)]) & R for Z in minimum
            ]
            G = reduce(or_, offers)
            best = max(offers, key=int.bit_count)
            assert claims[1] == R.bit_count() and (R ^ G).bit_count() == A
            aux = [
                list(nonzero(R ^ G)),
                list(nonzero(R ^ best)),
                list(nonzero(minimum[offers.index(best)])),
            ]
        new.append([i, j, s, claims[2][:3], aux, check(K, H)])
    return {
        "withdraw": controls,
        "physical": J,
        "bought": I,
        "weight": list(enumerate(dual)),
        "lines": sorted(counts.items()),
        "additional": new,
        "reference": replay(),
    }


if __name__ == "__main__":
    emit(run)
