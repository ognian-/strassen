"""Pack disjoint renewal events over a single path."""

from itertools import combinations

from ..fortyeight.marks import run as source


def run(times, inputs):
    def examine(events, audit):
        rows = []
        for n in range(4):
            for path in combinations(events, n):
                if sum(b[: len(a)] != a for a, b in combinations(path, 2)) > 3:
                    continue
                h, log, _ = audit(exchange=path)
                paid = {(tuple(p), i) for p, x in log for i in range(2) if x >> i & 1}
                rows.append([path, h, paid])
        U = sorted(set.union(*(q for p, h, q in rows)))
        from pysat.solvers import Solver

        P = [v for p, h, v in rows if h <= 18]
        A = sorted(set(map(frozenset, P)), key=lambda t: (len(t), sorted(t)))
        need = [s for s in A if not any(t < s for t in A)]
        for n in range(min(map(len, P)), 0, -1):
            with Solver(name="cadical195") as sat:

                def k(t, j, *, n=n):
                    return 1 + U.index(t) * n + j

                for t in U:
                    for i, j in combinations(range(n), 2):
                        sat.add_clause([-k(t, i), -k(t, j)])
                for s in need:
                    for j in range(n):
                        sat.add_clause([k(t, j) for t in sorted(s)])
                for j, t in enumerate(sorted(need[0])[:n]):
                    sat.add_clause([k(t, j)]) if len(need[0]) == n else None
                if sat.solve():
                    M = set(sat.get_model())
                    return [
                        len(rows),
                        len(P),
                        len(need),
                        min((len(v), h, p) for p, h, v in rows if h <= 18),
                        [[t for t in U if k(t, j) in M] for j in range(n)],
                    ]

    return source(times, inputs, examine)
