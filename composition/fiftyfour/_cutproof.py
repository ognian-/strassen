"""Fixed instrument budgets. Learn actual offending pairs and independently replay exclusion."""

from random import Random

import numpy as np
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical195, Glucose4


def search(data, B):
    # Bits are the true leading binary digits, kept in decreasing significance.
    X = np.asarray(data, dtype=np.uint64) >> (52 - B)
    rng = Random(87)
    pool = IDPool()
    with Cadical195() as solver:

        def cap(a, c):
            if not a:
                return c
            d = [pool.id() for k in range(min(B, len(a) + len(c)))]
            for i, x in enumerate(a):
                solver.add_clause([-x, d[i]])
                for j, y in enumerate(c):
                    if j + i + 2 > B:
                        solver.add_clause([-x, -y])
                        break
                    solver.add_clause([-x, -y, d[i + j + 1]])
            for j, y in enumerate(c):
                solver.add_clause([-y, d[j]])
            for i in range(len(d) - 1):
                solver.add_clause([-d[i + 1], d[i]])
            return d

        rows = []
        out = []
        for k in range(len(X)):
            row = [pool.id((k, j)) for j in range(1, B + 1)]
            for i in range(1, len(row)):
                solver.add_clause([-row[i], row[i - 1]])
            rows.append(row)
            out.append(row)
        while len(out) > 1:
            out = [cap(out[i], out[i + 1]) for i in range(0, len(out) - 1, 2)] + (
                out[-1:] if len(out) % 2 else []
            )

        conflicts = {}

        def add(i, j):
            x = (X[:, i] ^ X[:, j]).tolist()
            pos = tuple(r[B - int(y).bit_length()] for r, y in zip(rows, x) if y)
            if pos not in conflicts:
                solver.add_clause(list(pos))
                conflicts[pos] = (int(i), int(j))

        def check(plan):
            words = np.zeros(len(X[0]), dtype="uint64")
            for k, d in plan:
                words = (words << d) + (X[k] >> (B - d))
            ids = words.argsort(kind="stable")
            v = words[ids]
            y = np.flatnonzero(v[1:] == v[:-1])
            if not len(y):
                return True
            for k in rng.sample(list(map(int, y)), min(len(y), 200)):
                add(ids[k], ids[k + 1])
            return False

        for k in range(12, len(X)):
            check([(k, B)])
        best = B
        plans = []
        while solver.solve():
            widths = {}
            for v in solver.get_model():
                if v > 0 and (m := pool.obj(v)):
                    k, d = m
                    widths[k] = max(widths.get(k, 0), d)
            plan = sorted(widths.items())
            assert sum(widths.values()) <= B
            if check(plan):
                if (b := sum(widths.values())) < best:
                    best = b
                    plans = []
                if b == best:
                    plans.append(plan)
                solver.add_clause([-rows[i][j - 1] for i, j in plan])
    assert plans
    plans.sort()
    # Independent cardinality network and a different SAT implementation.
    # From the offending pairs recompute all allowed paid extensions.
    # Excluding every optimum covers all longer prefixes of its own addresses.
    with Glucose4() as audit:
        target = best

        def var(i, t):
            return target * i + t

        for i in range(len(data)):
            for t in range(2, target + 1):
                audit.add_clause([-var(i, t), var(i, t - 1)])
        seq = CardEnc.atmost(
            list(range(1, 1 + len(data) * target)),
            bound=target,
            encoding=EncType.seqcounter,
        )
        audit.append_formula(seq.clauses)
        for i, j in conflicts.values():
            clause = []
            for u, vals in enumerate(data):
                t = 53 - (vals[i] ^ vals[j]).bit_length()
                if t <= target:
                    clause.append(var(u, t))
            audit.add_clause(clause)
        for plan in plans:
            audit.add_clause([-var(u, k) for u, k in plan])
            assert len(
                {
                    tuple(data[u][i] >> (52 - k) for u, k in plan)
                    for i in range(len(data[0]))
                }
            ) == len(data[0])
        assert not audit.solve()
    return best, plans
