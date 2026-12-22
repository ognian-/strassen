"""Learn nonmonochromatic sets by exact graph colouring."""

from ..thirtythree.disclosure import signals
from ..thirtytwo.disclosure import coloring
from itertools import combinations
from functools import cache
from collections import Counter


def optimize(g, code, split):
    from pysat.solvers import Solver
    from pysat.formula import IDPool
    from pysat.card import CardEnc

    A = sorted({x for x, a, b in g})
    W = Counter(x for x, a, b in g)
    columns = {}
    full = (1 << len(A)) - 1
    for j in range(64):
        v = sum(((x >> j) & 1) << i for i, x in enumerate(A))
        if v not in (0, full) and v ^ full not in columns:
            columns.setdefault(v, j)
    from collections import defaultdict

    by = defaultdict(set)
    for x, a, b in g:
        by[a, b].add(x)

    @cache
    def color(edges):
        return coloring(edges)

    def score(H):
        return color(tuple(sorted(H)))

    restrictions = []
    stats = []
    for degree in range(4):
        V = IDPool()
        S = Solver(name="cadical195")
        terms = [(j,) for j in columns.values()]
        if degree:
            terms += list(combinations(columns.values(), 2))
            S.append_formula(
                CardEnc.atmost(
                    [V.id(t) for t in terms if len(t) == 2], degree, vpool=V
                ).clauses
            )
        for x in A:
            y = V.id()
            S.add_clause([-y])
            for t in terms:
                if all(x >> j & 1 for j in t):
                    u = V.id(t)
                    z = V.id()
                    S.append_formula([[-y, -u, -z], [y, u, -z], [-y, u, z], [y, -u, z]])
                    y = z
            q = V.id(x)
            S.append_formula([[-q, y], [q, -y]])
        for e, G in sorted(by.items()):
            for x in sorted(G):
                S.add_clause([-V.id(x), V.id((e, 1))])
                S.add_clause([V.id(x), V.id((e, 0))])

        def learn(edges):
            for i in [0, 1]:
                S.add_clause([-V.id((e, i)) for e in edges])

        for h in restrictions:
            learn(h)
        for step in range(3000):
            if not S.solve_limited():
                assert S.get_status() is False
                break
            model = set(S.get_model())
            part = {x for x in A if V.id(x) in model}
            cert = []
            for U in (part, set(A) - part):
                H = {e for e, G in by.items() if not G.isdisjoint(U)}
                z = score(H)
                if z[0] <= 13:
                    cert.append(z)
                    continue
                for e in sorted(H):
                    if score(H - {e})[0] > 13:
                        H.remove(e)
                restrictions.append(sorted(H))
                learn(H)
                break
            else:
                sol = [t for t in terms if V.id(t) in model]
                assert part == {
                    x for x in A if sum(all(x >> j & 1 for j in t) for t in sol) % 2
                }
                active = sorted({j for t in sol for j in t})

                @cache
                def price(rows):
                    if set(rows) <= part or not part.intersection(rows):
                        return (0, None)
                    return min(
                        (sum(W[x] for x in rows) + sum(price(r)[0] for r in G), j)
                        for j in active
                        if all(
                            G := [
                                tuple(x for x in rows if (x >> j) & 1 == b)
                                for b in (0, 1)
                            ]
                        )
                    )

                # Equal weight per observed conflict triple.
                return dict(
                    rows=len(A),
                    weight=sum(W.values()),
                    degree=degree,
                    terms=sol,
                    answers=sorted(part),
                    proof=cert,
                    failed=stats,
                    restrictions=restrictions,
                    adaptive=price(tuple(A)),
                    majority=2 * sum(W.values())
                    + min(
                        sum(W[x] for x in A if (x >> i ^ x >> j) & 1)
                        for i, j in combinations([3, 17, 18], 2)
                    ),
                )
        else:
            raise RuntimeError("cut limit")
        stats.append([degree, step])
    raise AssertionError


def run(times, inputs):
    return signals(optimize)
