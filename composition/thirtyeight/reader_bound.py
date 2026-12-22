"""An independent Boolean lower bound on three-way first hits."""

from ..thirtyseven.readers import packs
from .common import get


def run(times, inputs):
    from pysat.solvers import Solver
    from pysat.formula import IDPool
    from pysat.card import CardEnc, EncType

    Q = packs()
    A, B, C = [
        {x: i for i, (p, v) in enumerate(g) for x in v[:-1]} for _, g in Q["packs"]
    ]
    V = IDPool()
    # Select a B probe for each C first hit. A different B can cover
    # an A before the first C probe that would otherwise pay for it.
    pairs = sorted({(A.get(x, -1), b, C.get(x, -1)) for x, b in B.items()})
    options = sorted({(a, b, k) for a, b, c in pairs for k in (-1, c)})
    formula = []
    for b0 in range(80):
        row = [V.id(t) for t in options if t[1] == b0]
        formula.extend(CardEnc.equals(row, 1, vpool=V).clauses)
    for c in range(61):
        row = [V.id(t) for t in options if t[2] == c]
        formula.extend(CardEnc.equals(row, 1, vpool=V).clauses)
    for a, b, c in options:
        if a >= 0 and c >= 0:
            formula.append(
                [-V.id((a, b, c)), V.id(a)]
                + [V.id(t) for t in options if t[0] == a and t[2] == -1]
            )
    plan = get("readers", inputs)["plan"]
    cost = sum(len(t[1]) == 3 for t in plan)
    formula.extend(
        CardEnc.atmost(
            [V.id(a) for a in range(83)], cost - 1, encoding=EncType.totalizer, vpool=V
        ).clauses
    )
    with Solver(name="cadical195", bootstrap_with=formula) as S:
        ok = S.solve()
        return dict(cost=cost, cheaper=ok, clauses=len(formula), variables=V.top)
