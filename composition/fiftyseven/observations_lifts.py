"""Finite two-site lift certificates, with a choice of active ordinary clients."""

from itertools import combinations

import z3

C4 = [(0, 1), (1, 2), (2, 3), (3, 0)]
STAR = [(0, 1), (0, 2), (0, 3)]
PAIRS = list(combinations(range(4), 2))
PANEL = [
    (
        STAR,
        (0, 1, 2),
        [[0, 0, -3, -1, -1], [0, -3, 0, -1, -1], [0, 3, 3, 2, 5], [-4, -4, 0, -2, -5]],
    ),
    (
        STAR,
        (1, 2, 3),
        [[-2, 0, 0, 0, 0], [0, 0, -1, -2, -1], [0, -1, -2, 0, -1], [0, -2, 0, -1, -1]],
    ),
    (
        C4,
        (0, 1),
        [[0, 0, -2, -1, -1], [-1, -2, 0, 0, -1], [0, 0, 0, -2, 0], [-2, -1, 0, 0, -1]],
    ),
    (
        C4,
        (0, 2),
        [[0, 0, -2, -1, -1], [0, 2, 3, 3, 5], [2, 0, 0, 1, 2], [-1, 0, 2, -1, 1]],
    ),
    (PAIRS, (), [[int(i == j) for j in range(4)] + [1] for i in range(4)]),
]


def scores(X, edges, active):
    for mask in PAIRS:
        values = [sum(row[j] for j in mask) - row[4] for row in X]
        yield [values[i] for i in active] + [
            values[i] + values[j] + 1 for i, j in edges
        ]


def optimal():
    report = []
    for edges, active, A in PANEL:
        spread = max(max(row[:4]) - min(row[:4]) for row in A)
        X = [
            [x - min(r[:4]) + 1 for x in r[:4]] + [r[4] + 2 * (1 - min(r[:4]))]
            for r in A
        ]
        M = list(scores(X, edges, active))
        assert all(sum(x > 0 for x in r) == 1 for r in M)
        assert all(sum(x > 0 for x in r) == 1 for r in zip(*M))
        p = [[z3.Int(f"r{i}{j}") for j in range(5)] for i in range(4)]
        S = z3.SolverFor("QF_LIA")
        for r in p:
            S.add(*(u - v < spread for u in r[:4] for v in r[:4]))
        tests = list(scores(p, edges, active))
        # All six two-subsets must be private and every test indispensable.
        S.add(tests[0][0] > 0)
        for row in tests:
            S.add(z3.Sum(*(z3.If(v > 0, 1, 0) for v in row)) == 1)
        for row in zip(*tests):
            S.add(z3.Or(*(v > 0 for v in row)))
        assert S.check() == z3.unsat
        report.append([edges, active, spread, X, M])
    return report


def bridge():
    # Physical root profiles with h=48 from the LV three-gate menu.
    gross = {1: 476, 2: 446, 6: 493}
    mapping = {(0, 1): 6, (0, 2): 2, (1, 2): 1}
    benefits = {e: 48 + min(gross.values()) - gross[j] for e, j in mapping.items()}
    bills = []
    for i in range(3):
        lost = [v for e, v in benefits.items() if i not in e]
        assert len(lost) == 1
        bills.append([i, lost[0], max(benefits[e] for e in mapping if i in e)])
    return bills
