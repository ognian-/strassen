"""One optional refill. Overlap the last two layers with initial states."""

from functools import cache
from itertools import product

from composition.twentyfive.fold import cover

from ..twentyeight.fold import BITS, XXIV, get, graph, intersections
from .common import old


@cache
def data():
    cells = get("dispatch", XXIV)["cells"]
    n, bad, finals = graph(cells, 2)
    assert not bad and n == 103
    return cells, finals


@cache
def ok(g):
    return all(intersections(g, data()[0]))


def initial(b, omit=False, *, candidates=False):
    G = {tuple(sorted({x for t in f if t & b for x in (t, t ^ b)})) for f in data()[1]}
    yes = set()

    @cache
    def visit(g):
        if not g:
            return
        if ok(g):
            yes.add(g)
            return
        for x in g:
            visit(tuple(y for y in g if x != y))

    for g in sorted(G):
        visit(g)
    if omit:
        yes = {g for g in yes if not {391, 422} <= {x | b for x in g}} | {
            (x,) for x in range(512)
        }
    small = set(yes)
    for g in yes:
        for t in yes:
            if len(t) < len(g) and set(t) <= set(g):
                small.discard(t)
    return sorted(small) if candidates else cover(sorted(small))[0]


def build(b, split=False, spare=False, flex=True):
    groups = initial(b)
    if split:
        groups = [
            t
            for g in groups
            for t in ([[g[0]], [g[1]]] if {x | b for x in g} == {391, 422} else [g])
        ]
    ids = {x: i for i, g in enumerate(groups) for x in g}
    B = [{v | b for v in g} for g in groups]
    dest = [ids[min(g)] for g in B]
    fix = [i for i, t in enumerate(dest) if t == i]

    def accept(g):
        return ok(tuple(sorted(g)))

    def nexts(g, e):
        return {x | e for x in g}

    mask = list(map(set, groups))
    third = list(map(set, B))
    go = {(i, b): j for i, j in enumerate(dest)}
    active = fix[:]
    if flex:
        for i in range(len(groups)):
            if i not in fix:
                B[i] = set()
                third[i] = set()
                active.append(i)
    if spare:
        active.append(len(groups))
        groups.append([])
        mask.append(set())
        third.append(set())
        B.append(set())
        fix.append(len(groups) - 1)

    def options(i, e):
        nxt = nexts(B[i], e)
        now = nexts(third[i], e)

        def check(j):
            if not accept(mask[j] | now):
                return False
            if nxt <= third[j]:
                return True
            for f in BITS:
                a = nexts(nxt | third[j], f)
                if (j, f) in go:
                    a |= mask[go[j, f]]
                if not accept(a):
                    return False
            return True

        return sorted(
            [j for j in active if check(j)],
            key=lambda j: (
                int(bool(nxt) and not B[j])
                * (-1 if i in fix and nxt == {399, 430} else 1),
                len(nxt - third[j]),
                len(now - mask[j]),
                j,
            ),
        )

    def assign(i, e, j):
        go[i, e] = j
        mask[j] |= nexts(third[i], e)
        third[j] |= nexts(B[i], e)
        for f in BITS:
            if (j, f) in go:
                mask[go[j, f]] |= nexts(third[j], f)
                assert accept(mask[go[j, f]])

    def choose(i, e):
        n = nexts(B[i], e)
        j = ids[min(n)]
        return n <= B[j]

    # Handle the exceptional arcs, then their immediate successors.
    missing = {
        (i, e)
        for i in fix
        for e in BITS
        if B[i] and (i, e) not in go and not choose(i, e)
    }
    for i, e in sorted(missing):
        c = options(i, e)
        if not c:
            return dict(blocked=[i, e, sorted(third[i])])
        assign(i, e, c[0])
    while True:
        extra = [
            (i, e) for i in active if B[i] != third[i] for e in BITS if (i, e) not in go
        ]
        if not extra:
            break
        for i, e in extra:
            c = options(i, e)
            if not c:
                return dict(blocked=[i, e, sorted(third[i])])
            assign(i, e, c[0])
    for i in fix:
        for e in BITS:
            if B[i] and (i, e) not in go:
                assign(i, e, ids[min(nexts(B[i], e))])
    for x in range(512):
        i = ids[x]
        for e in [b, b]:
            i = go[i, e]
            x |= e
            assert x in mask[i]
        for e, f in product(BITS, repeat=2):
            j = go[i, e]
            assert x | e in mask[j] and x | e | f in mask[go[j, f]]
    assert all(accept(g) for g in mask)
    return dict(
        width=len(groups),
        initial=groups,
        reach=list(map(sorted, mask)),
        updates=[[go.get((i, e), i) for e in BITS] for i in range(len(groups))],
        arcs=len(missing),
    )


def run(times, inputs):
    prior = old("fold")
    lower = {b: n for b, c, n, *_ in prior["one_refill"] if b == c}
    rows = []
    for b in BITS:
        assert len(initial(b)) == lower[b]
        row = build(b)
        if "blocked" in row:
            retry = build(b, spare=True)
            row = dict(
                first=row["blocked"],
                omit=len(initial(b, True)),
                **(
                    retry
                    if "width" in retry
                    else dict(second=retry["blocked"], **build(b, True))
                ),
            )
        rows.append(dict(bit=b, lower=lower[b], **row))
    return rows
