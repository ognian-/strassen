"""Resolve nonprivate six-run assignments by alternative residual covers."""

from itertools import combinations, permutations
from math import comb, factorial

from pysat.solvers import Solver

from ._write import emit


def trial(lengths, repair=False):
    r = sum(lengths)
    single = 6 - len(lengths)
    n = (r + single) // 2 + 1
    E = [
        (i, i + 1)
        for i in range(r - 1)
        if i + 1 not in [sum(lengths[:j]) for j in range(1, len(lengths))]
    ]

    def cover(s):
        return all(s >> a & 1 or s >> b & 1 for a, b in E)

    minimal = [
        s
        for s in range(1 << r)
        if cover(s) and all(not cover(s ^ (1 << i)) for i in range(r) if s >> i & 1)
    ]
    plans = {}

    def safe(s, x):
        return all(not cover((s | x) ^ (1 << i)) for i in range(r) if s >> i & 1)

    solver = Solver(name="g4")
    lines = [None]
    total = 0
    for s in minimal:
        K = tuple(i for i in range(r) if s >> i & 1)
        a = single + sum(safe(s, 1 << i) for i in range(r) if i not in K)
        for vals in permutations(range(n), len(K)):
            u = set(range(n)) - set(vals)
            extra = [i for i in u if i + 1 in u]
            for k in range(3):
                wins = [
                    q
                    for q in combinations(sorted(u), k)
                    if all(i in q or i + 1 in q for i in extra)
                ]
                if wins:
                    break
            fee = [1, a, a * (a - 1) - 2 * (n - 4)][k]
            total += fee
            start = len(lines)
            lines.extend((s, vals, q) for q in wins)
            goal = list(range(start, len(lines)))
            plans[s, vals] = goal
            solver.add_clause(goal)
            for i, j in combinations(goal, 2):
                solver.add_clause([-i, -j])
    used = 0
    clauses = set()
    extra_records = []
    for Z in range(1 << r):
        K = tuple(i for i in range(r) if Z >> i & 1)
        if not cover(Z) or not 0 <= n - len(K) <= single:
            continue
        # A labelled cover is private if no member could be omitted.
        family = [(s, [i for i in K if s >> i & 1]) for s in minimal if s & Z == s]
        used += factorial(n) * comb(single, n - len(K))
        if any(safe(s, Z) for s, J in family):
            continue
        for vals in permutations(range(n), len(K)):
            A = dict(zip(K, vals))
            B = dict(zip(vals, K))
            options = []
            for s, U in family:
                for j in plans[s, tuple(A[i] for i in U)]:
                    _, _, q = lines[j]
                    x = sum(1 << B[h] for h in q if h in B)
                    if safe(s, x):
                        options.append(j)
            if repair and len(K) == 4 and (Z == 29 or Z == 23):
                a = A[0] if Z == 29 else A[4]
                b = A[2]
                seq = sorted(set(range(6)) - {a, b})
                c, d = sorted(A[i] for i in ([3, 4] if Z == 29 else [0, 1]))
                if seq[-1] - seq[0] == 3 and c == seq[1] and d == seq[2]:
                    assert all(i in vals or i + 1 in vals for i in range(5))
                    extra_records.append(sorted(A.items()))
                    continue
            clauses.add(tuple(options))
    for row in sorted(clauses):
        solver.add_clause(list(row))
    sat = solver.solve()
    print(lengths, total, used, len(lines), len(clauses), sat, flush=True)
    ans = []
    if sat:
        model = set(solver.get_model())
        ans = [
            lines[i]
            for i in range(1, len(lines))
            if i in model and len(plans[lines[i][:2]]) > 1
        ]
        assert all(any(i in model for i in c) for c in clauses)
    solver.delete()
    return [
        lengths,
        total + len(extra_records),
        used,
        len(lines),
        len(clauses),
        sat,
        ans,
        extra_records,
    ]


def run():
    return [trial(s) for s in [[3], [5], [3, 3]]] + [trial([5], True)]


if __name__ == "__main__":
    emit(run)
