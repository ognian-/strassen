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

    from .common import get

    base = get("harmonics")
    restrictions = [list(map(tuple, g)) for g in base["restrictions"]]
    assert len(restrictions) == 26 and all(score(h)[0] > 13 for h in restrictions)
    result = []
    cap = 6
    degree = 2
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
    for t in terms:
        for j in t:
            S.add_clause([-V.id(t), V.id(("input", j))])
    S.append_formula(
        CardEnc.atmost(
            [V.id(("input", j)) for j in columns.values()], cap, vpool=V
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

    # Block complete supports in the outer loop. Exhaust every polynomial
    # inside each via assumptions on the six support flags.
    while S.solve():
        model = set(S.get_model())
        active = sorted(j for j in columns.values() if V.id(("input", j)) in model)
        assert len(active) == 6
        pins = [V.id(("input", j)) for j in active]
        local = [t for t in terms if set(t) <= set(active)]
        feasible = []
        attempts = 0
        while S.solve(assumptions=pins):
            attempts += 1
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
                def price(rows, extra=None):
                    if set(rows) <= part or not part.intersection(rows):
                        return (0, None)
                    return min(
                        (
                            sum(W[x] for x in rows)
                            + sum(price(r, extra)[0] for r in G),
                            j,
                        )
                        for j in active + ([] if extra is None else [extra])
                        if all(
                            G := [
                                tuple(x for x in rows if (x >> j) & 1 == b)
                                for b in (0, 1)
                            ]
                        )
                    )

                assert len(active) == 6
                feasible.append([price(tuple(A)), price(tuple(A), 10), sol, cert])
                S.add_clause(
                    [-V.id(t) if t in sol else V.id(t) for t in local]
                    + [-x for x in pins]
                )
        result.append([active, attempts, sorted(feasible)])
        S.add_clause([-x for x in pins])
    S.delete()
    return dict(supports=result, cuts=restrictions)


def run(times, inputs):
    return signals(optimize)
