"""Independent symbolic comparison on arbitrary triples of terminal prices."""

from functools import cache
from itertools import permutations


def audit(n, fee):
    from z3 import And, Or, Real, SolverFor, Xor, unsat

    # Subtract the proposed universal cap from every class price.
    A = [[Real(f"a{i}_{j}") for j in range(3)] for i in range(n)]
    U = (1 << n) - 1

    @cache
    def allowed(S, npaid, spent):
        return Or(
            *(
                And(*(A[i][j] <= -npaid * fee for i in range(n) if S >> i & 1))
                for j in range(2 + spent)
            )
        )

    @cache
    def game(C, D, d):
        choices = [allowed(C | D, max(0, d - 1), not C)]
        if d < 4:
            for i in range(n):
                b = [(C & m, D & m | C & ~m) for m in (1 << i, U ^ (1 << i))]
                if all(x | y for x, y in b):
                    choices.append(And(*(game(x, y, d + 1) for x, y in b)))
        return Or(*choices)

    @cache
    def truth(S, t):
        opts = [allowed(S, t, True)]
        if t < 3 and S.bit_count() > 1:
            for i in range(n):
                if S >> i & 1:
                    opts.append(
                        And(allowed(1 << i, t + 1, True), truth(S ^ (1 << i), t + 1))
                    )
        return Or(*opts)

    labels = [1 << i for i in range(n)]
    cases = [allowed(U, 0, False)]
    for i, j in permutations(labels, 2):
        X, Y, Z = U ^ i, U ^ j, U ^ i ^ j
        base = And(allowed(i, 1, False), truth(U, 1))
        cases.append(And(base, allowed(X, 1, False)))
        if Z:
            late = And(base, allowed(Z, 3, False))
            cases.append(And(late, allowed(j, 3, False), allowed(X, 3, True)))
            cases.append(
                And(
                    late,
                    allowed(j, 2, False),
                    Or(
                        And(truth(Y, 2), allowed(X, 3, True)),
                        And(truth(X, 2), allowed(Y, 3, True)),
                    ),
                )
            )
    if n == 4:
        for i, j, k, l in permutations(labels):
            cases.append(
                And(
                    allowed(U, 3, True),
                    allowed(i, 1, False),
                    allowed(j, 2, False),
                    allowed(l, 3, False),
                    Or(allowed(k, 3, False), allowed(k | l, 2, False)),
                )
            )
    solver = SolverFor("QF_LRA")
    solver.add(Xor(Or(*cases), game(U, 0, 0)))
    status = solver.check()
    assert status == unsat
    return [n, fee, len(cases), game.cache_info().currsize, str(status)]


def run(times, inputs):
    return [audit(n, f) for n in range(1, 7) for f in (0, 1)]
