"""Three arms, split one doubleton per arm and a second on one arm.
A certificate of equality is closed under all letters."""

from ..fortyone.common import past
from ..thirtyfour.fold import triple, replay
from itertools import product
from collections import defaultdict
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


def run(times, inputs, open_location=False, budget=1):
    panel = {v[1]: v for v in past(32, "fold")["literal"]}
    tags = past(38, "dispatch")["tags"]

    def solve(arms, first):
        pool = IDPool()
        clauses = []
        selected = {}
        outputs = defaultdict(list)
        successors = {}
        inputs = {}
        size = 4
        for t in tags:
            _, _, n, G, H, _ = panel[t]
            size += n
            keys = {}
            for i, g in enumerate(G):
                if t in arms and len(g) == 2:
                    v = pool.id()
                    selected[t, i] = v
                    keys[i] = [(i, -v), (n + i, v), (2 * n + i, v)]
                    for j, part in enumerate([g, g[:1], g[1:]]):
                        outputs[tuple(part)].append((t, j * n + i, v if j else -v))
                else:
                    keys[i] = [(i, None)]
                    outputs[tuple(g)].append((t, i, None))
            if t in arms:
                clauses.extend(
                    CardEnc.equals(
                        [v for (k, i), v in selected.items() if k == t],
                        arms[t],
                        vpool=pool,
                        encoding=EncType.seqcounter,
                    ).clauses
                )
            for i, row in enumerate(H):
                succ = []
                for j, q in enumerate(row):
                    # Edge destinations are one-hot, with both pieces
                    # inheriting the same outgoing assignments.
                    choices = keys[q][:]
                    if len(choices) > 1:
                        (_, neg), (a, v), (b, _) = choices
                        x, y = pool.id(), pool.id()
                        inputs[t, i, j] = y
                        clauses.extend([[-x, v], [-y, v], [-v, x, y], [-x, -y]])
                        choices = [(q, neg), (a, x), (b, y)]
                    succ.append(choices)
                for k, _ in keys[i]:
                    successors[t, k] = succ
        # On the observed arm the first split is installed and sealed.
        # The fourth may go to any other arm.
        for (t, i), var in selected.items():
            if t == first and not open_location:
                clauses.append([var if i == frozen else -var])
        editable = []
        for (t, i, j), var in inputs.items():
            if t == first:
                editable.append(-var if [i, j] in route else var)
        clauses.extend(
            CardEnc.atmost(
                editable, budget, vpool=pool, encoding=EncType.seqcounter
            ).clauses
        )
        pairs = {}
        credit = []
        for nodes in outputs.values():
            assert len(set(t for t, _, _ in nodes)) == len(nodes)
            for j, (b, y, s) in enumerate(nodes[1:], 1):
                matches = []
                for a, x, r in nodes[:j]:
                    e = pool.id()
                    pairs[a, x, b, y] = e
                    if r:
                        clauses.append([-e, r])
                    if s:
                        clauses.append([-e, s])
                    matches.append(e)
                if len(matches) == 1:
                    credit.append(e)
                else:
                    v = pool.id()
                    clauses.append([-v, *matches])
                    credit.append(v)
        for (a, x, b, y), e in pairs.items():
            for U, V in zip(successors[a, x], successors[b, y], strict=True):
                for (i, u), (j, v) in product(U, V):
                    q = pairs.get((a, i, b, j))
                    clauses.append(
                        [-e, *[-c for c in (u, v) if c], *([q] if q else [])]
                    )

        # A sorting network counts later nodes admitted to an earlier class.
        def trial(b):
            extra = CardEnc.atleast(
                credit, bound=size - b, vpool=pool, encoding=EncType.cardnetwrk
            )
            with Solver(
                name="cadical195", bootstrap_with=clauses + extra.clauses
            ) as solver:
                if not solver.solve():
                    return
                model = set(solver.get_model())
                logs = []
                data = []
                for t in tags:
                    x, _, n, G, H, _ = panel[t]
                    split = [
                        i for (k, i), v in selected.items() if k == t and v in model
                    ]
                    changes = [
                        (i, j)
                        for (k, i, j), v in inputs.items()
                        if k == t and v in model
                    ]
                    g = [r[:] for r in G]
                    h = [r[:] for r in H]
                    for i in split:
                        g.append(g[i][1:])
                        g[i] = g[i][:1]
                    for i, j in changes:
                        h[i][j] = n + split.index(h[i][j])
                    h.extend(h[i][:] for i in split)
                    replay(x, t, g, h)
                    logs.append([t, split, changes])
                    data.append([x, t, len(g), g, h, None])
                price = triple(data)[0]
                assert price <= b
                return [price, logs]

        bound = 1015
        tried = []
        while True:
            result = trial(bound)
            tried.append([bound, result])
            if not result:
                break
            bound = result[0] - 1
        return [
            arms,
            size,
            len(selected),
            len(inputs),
            len(clauses),
            len(credit),
            tried,
        ]

    from ..fortytwo.common import get

    controls = get("dispatch")
    result = []
    for idx, first in enumerate(tags):
        _, [frozen], route = next(
            r for r in controls[(idx + 1) % 3][-1][-2][1][1] if r[0] == first
        )
        result.append(
            [
                first,
                frozen,
                route,
                [
                    solve({t: 1 + (t == a) for t in tags}, first)
                    for a in tags
                    if a != first
                ],
            ]
        )
    return result
