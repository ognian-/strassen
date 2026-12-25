"""Three arms, split one doubleton per arm and a second on one arm.
A certificate of equality is closed under all letters."""

from collections import defaultdict
from itertools import product

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

from ..fortyone.common import past
from ..thirtyfour.fold import replay, triple


def run(
    times,
    inputs,
    open_location=False,
    budget=1,
    deviation=None,
    diagnose=None,
    installs=None,
    edits=None,
    seal_all=False,
    seal_prefix=233,
    skip_seals=(),
    inspect_solutions=None,
    state_limit=1010,
):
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
        # Keep the first installation. Freeze all input redirects before a row boundary.
        seals = {}
        for tag, parts, redirects in installs or [(first, [frozen], route)]:
            for part in parts:
                clauses.append([selected[tag, part]])
            for (t, i, j), var in inputs.items():
                if (
                    t == tag
                    and i < boundary
                    and (t, i, j) not in skip_seals
                    and (deviation is None or i not in deviation)
                ):
                    lit = var if [i, j] in redirects else -var
                    if diagnose or edits is not None:
                        seals[lit] = (t, i, j) if installs else (i, j)
                    else:
                        clauses.append([lit])
        if edits is not None:
            clauses.extend(
                CardEnc.atmost([-x for x in seals], bound=edits, vpool=pool).clauses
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
                if inspect_solutions is not None:
                    inspect_solutions(solver, selected, inputs, pairs)
                    return
                if diagnose:
                    diagnose(solver, seals)
                    return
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

        bound = state_limit
        tried = []
        while True:
            result = trial(bound)
            tried.append([bound, result])
            if not result:
                break
            if state_limit == 1010:
                assert result[0] == 1010
            break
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
    first = 4
    _, [frozen], route = next(r for r in controls[1][-1][-2][1][1] if r[0] == first)
    if deviation is not None:
        boundary = max(t[2] for t in panel.values()) if seal_all else seal_prefix
        return solve({4: 2, 16: 1, 64: 1}, first)[-1][0][1]
    lo, hi = 0, panel[first][2] + 1
    tests = []
    for boundary in (0, hi - 1):
        row = solve({4: 2, 16: 1, 64: 1}, first)
        tests.append([boundary, row[-1]])
    assert tests[0][1][0][1]
    if not tests[1][1][0][1]:
        hi -= 1
        while lo + 1 < hi:
            boundary = (lo + hi) // 2
            row = solve({4: 2, 16: 1, 64: 1}, first)
            tests.append([boundary, row[-1]])
            if row[-1][0][1]:
                lo = boundary
            else:
                hi = boundary
    else:
        lo = hi - 1
    return dict(last=lo, first_failure=hi, tests=tests, frozen=frozen, route=route)
