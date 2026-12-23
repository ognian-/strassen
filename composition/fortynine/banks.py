"""Generate new necessary direction cuts from every failed deletion by exact elimination."""

from itertools import combinations
from math import gcd

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

from ..fortyfive.variations import run as source


def separate(ids, cost, systems):
    # Every ten-set that survives two deletions hits each nonzero direction at least three times.
    n = len(ids)
    labels = list(range(1, n + 1))
    pool = IDPool(start_from=n + 1)
    solver = Solver(name="cadical195")

    def require(seq, k):
        solver.append_formula(
            CardEnc.atleast(seq, k, vpool=pool, encoding=EncType.seqcounter).clauses
        )

    require(labels, 10)
    solver.append_formula(
        CardEnc.atmost(labels, 10, vpool=pool, encoding=EncType.seqcounter).clauses
    )
    cuts = set()
    proof = []

    def learn(T, z):
        support = tuple(
            j for j, i in enumerate(ids, 1) if sum(a * b for a, b in zip(T[i], z))
        )
        if support not in cuts:
            cuts.add(support)
            if len(support) < 3:
                solver.add_clause([])
            else:
                require(list(support), 3)
            proof.append([systems.index(T), z, sum(1 << (j - 1) for j in support)])

    for T in systems:
        for i in range(8):
            learn(T, [int(i == j) for j in range(8)])

    def normal(A):
        B = {}
        for v in A:
            while any(v):
                j = next(i for i, t in enumerate(v) if t)
                if j not in B:
                    B[j] = v
                    break
                v = [a * B[j][j] - v[j] * b for a, b in zip(v, B[j])]
                if any(v):
                    d = gcd(*v)
                    v = [a // d for a in v]
        if len(B) == 8:
            return
        z = [0] * 8
        z[next(i for i in range(8) if i not in B)] = 1
        for i, v in sorted(B.items(), reverse=True):
            c = -sum(a * b for a, b in zip(z, v))
            z = [a * v[i] for a in z]
            z[i] = c
            d = gcd(*z)
            z = [a // d for a in z]
        return z

    rows = []

    def trial(k):
        start = len(cuts)
        calls = 0
        while solver.solve(assumptions=[-i for i in range(k + 1, n + 1)]):
            calls += 1
            L = [ids[i - 1] for i in solver.get_model() if 1 <= i <= n]
            assert len(L) == 10
            old = len(cuts)
            for T in systems:
                for q in combinations(L, 8):
                    z = normal([T[i] for i in q])
                    if z:
                        learn(T, z)
            if old == len(cuts):
                assert all(
                    not normal([T[i] for i in q])
                    for T in systems
                    for q in combinations(L, 8)
                )
                rows.append([k, calls, start, len(cuts), L, sum(cost[i] for i in L)])
                return True
        rows.append([k, calls, start, len(cuts), [], None])
        return False

    a, b = 46, n + 1
    while b - a > 1:
        m = min(a + 8, (a + b) // 2)
        if trial(m):
            b = m
        else:
            a = m
    solver.delete()
    # Independently reprice the necessity certificate from the stored masks.
    core = []
    if b > n:

        def feasible(rows):
            pool = IDPool(start_from=n + 1)
            with Solver(name="glucose4") as sat:
                sat.append_formula(
                    CardEnc.atmost(
                        labels, 10, vpool=pool, encoding=EncType.seqcounter
                    ).clauses
                )
                for j in rows:
                    mask = proof[j][2]
                    variables = [i for i in labels if mask >> (i - 1) & 1]
                    if len(variables) < 3:
                        return False
                    sat.append_formula(
                        CardEnc.atleast(
                            variables, 3, vpool=pool, encoding=EncType.seqcounter
                        ).clauses
                    )
                return sat.solve()

        core = list(range(len(proof)))
        assert not feasible(core)
        # Repeated supports are already suppressed. Try removing chunks of cuts.
        for j in range(0, len(proof), 12):
            rest = [i for i in core if not j <= i < j + 12]
            if not feasible(rest):
                core = rest
    return dict(
        ids=ids, core=core, n=n, first=b if b <= n else None, trials=rows, proof=proof
    )


def run(times, inputs):
    return source(times, inputs, level=-1, systems_audit=separate)
