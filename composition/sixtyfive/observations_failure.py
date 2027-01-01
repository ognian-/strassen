"""Which physical children are compulsory under one fixed nine-parent purchase?"""

from ..sixtyfour.observations_replay import Glucose42, box, cnf, past, rup
from ._write import emit
from .observations_damage import ALL, physical

OTHER = [
    [
        [27, 29, 38, 57, 63],
        [22, 24, 45, 47, 55, 58],
        [17, 23, 25, 35, 38, 43, 62],
        [15, 36, 41, 47, 52, 57],
        [18, 23, 26, 48, 56],
        [2, 22, 34, 35, 51, 52],
        [0, 17, 32, 53],
        [0, 2, 8, 10, 21, 28],
        [4, 6, 13, 15],
    ],
    [
        [22, 29, 43, 53, 62],
        [21, 31, 39, 46, 56, 58],
        [17, 25, 27, 38, 41, 47, 62],
        [4, 9, 36, 41, 47, 63],
        [18, 23, 26, 48, 56],
        [2, 19, 22, 34, 51, 52],
        [0, 17, 32, 49],
        [2, 10, 11, 12, 21, 29],
        [4, 6, 13, 15],
    ],
    [
        [22, 27, 45, 55, 58],
        [20, 22, 46, 47, 57, 59],
        [21, 23, 29, 38, 41, 47, 62],
        [9, 31, 36, 41, 52, 63],
        [18, 23, 26, 48, 56],
        [2, 22, 34, 35, 51, 52],
        [0, 17, 32, 53],
        [0, 2, 10, 11, 21, 28],
        [4, 6, 13, 15],
    ],
]


def run():
    T = past(59, "nine")["other"][34]
    D = T[2]
    A, P, _ = physical(T, [[]] * 9)
    W = [set(map(tuple, K)) for K in past(65, "observations_budgets")["loss"]["menus"]]
    for R in OTHER:
        K = physical(T, R)[2]
        assert len(set(K)) == 49
        u = 0
        for t in K:
            u |= box(t)
        assert u == ALL
        W.append(set(K))
    M = sorted(set.intersection(*W))
    assert len(M) == 4
    proofs = []
    for i in range(9):
        B = D.copy()
        B[i] += 1
        Q = cnf(A, B, D=D)
        bans = [[-64 * k - P[k].index(x) - 1 for k in range(9) if x in P[k]] for x in M]
        assert all(len(L) == 1 for L in bans)
        with Glucose42(bootstrap_with=Q) as s:
            votes = []
            for e in bans:
                s.conf_budget(8800)
                votes.append(s.solve_limited(assumptions=e))
        assert votes == [False] * 4
        Q.extend([[v] for v in bans[0]])
        with Glucose42(bootstrap_with=Q, with_proof=True) as g:
            g.conf_budget(12000)
            assert g.solve_limited() is False
            count, depth, _ = rup(Q, g.get_proof())
        proofs.append([i, len(Q), votes, count, depth])
    return {"changes": OTHER, "common": M, "receipts": proofs}


if __name__ == "__main__":
    emit(run)
