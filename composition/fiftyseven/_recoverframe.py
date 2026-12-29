"""Exact purchase of an unordered set repairing every single scalar loss."""

from math import gcd

from pysat.solvers import Minicard


def install(g, matrix):
    """Emit divisibility cuts on demand and a complete positive certificate."""
    n = len(matrix)
    assert all(len(v) == len(g) for v in matrix)
    assert all(gcd(r, *(v[i] for v in matrix)) == 1 for i, r in enumerate(g))
    covers = {}

    def add(i, d):
        # If d=0 the current subgroup itself is zero.
        clause = tuple(j + 1 for j, v in enumerate(matrix) if (v[i] % d if d else v[i]))
        assert clause
        if clause not in covers:
            covers[clause] = i, d
            return clause

    for j, r in enumerate(g):
        for d in (2, 3):
            if r % d == 0:
                add(j, d)

    ids = list(range(1, n + 1))
    checks = []
    for size in range(n + 1):
        with Minicard(bootstrap_with=list(covers)) as solver:
            solver.add_atmost(ids, size)
            tries = 0
            while solver.solve():
                tries += 1
                chosen = [k - 1 for k in solver.get_model() if 1 <= k <= n]
                assert len(chosen) <= size
                reject = False
                for j, u in enumerate(g):
                    d = gcd(u, *(matrix[k][j] for k in chosen))
                    if d != 1:
                        c = add(j, d)
                        if c:
                            solver.add_clause(c)
                        reject = True
                if not reject:
                    assert len(chosen) == size
                    return chosen, checks + [[size, tries, len(covers)]]
            checks.append([size, tries, len(covers)])
    raise ValueError("the complete catalogue was admitted but no solution was found")
