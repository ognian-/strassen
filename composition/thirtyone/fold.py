"""Anchor simultaneous position-two and position-three obligations."""

from functools import cache
from itertools import product

from ..thirty.fold import BITS, P, U, good, initial
from .common import old


def lower(b, flags):
    # Each anchor gives the current set, successors under b, and after b,b.
    anchors = [[(y,), (y,), (y,)] for y in U if y != 422]
    anchors[U.index(391)] = [(391, 422)] * 3
    for f, p in zip(flags, P):
        if not f:
            anchors.append([p, p, ()])
        else:
            anchors[[x for x in U if x != 422].index(p[0])] = [p, p, (p[0],)]
            anchors.append([tuple(x | 8 for x in p), (p[0] | 8,), ()])
    assert len(anchors) == 15
    R = tuple(x | 64 for x in P[0])
    assert good(R) and all(not good(R + now) for now, *_ in anchors)
    anchors.append([R, (), ()])
    groups = initial(b, candidates=True)
    ensure = [set() for _ in anchors]
    masks = []

    def visit(g, a, w):
        now, nxt, end = anchors[a]
        t = tuple(y | b for y in g)
        if (
            good(now + g)
            and (not nxt + t or good(nxt + t))
            and (not end + t or good(end + t))
        ):
            w.add(sum(1 << x for x in g))
        elif g:
            for i in range(len(g)):
                visit(g[:i] + g[i + 1 :], a, w)

    for g in groups:
        masks.append(sum(1 << x for x in g))
        for a, w in enumerate(ensure):
            visit(g, a, w)
    for a, w in enumerate(ensure):
        masks.extend(
            x | (1 << (512 + a))
            for x in sorted(w)
            if not any(x != y and x & y == x for y in w)
        )
    cols = [[] for _ in range(528)]
    for m in masks:
        x = m
        while x:
            t = x & -x
            cols[t.bit_length() - 1].append(m)
            x -= t
    order = sorted(range(528), key=lambda j: len(cols[j]))
    by_count = [
        sum(1 << j for j in order if len(cols[j]) == k)
        for k in sorted(set(map(len, cols)))
    ]

    @cache
    def solve(left):
        if not left:
            return ()
        v = next(x & left for x in by_count if x & left)
        i = (v & -v).bit_length() - 1
        return min(((m, *solve(left & ~m)) for m in cols[i]), key=len)

    solution = solve((1 << 528) - 1)
    return [flags, len(solution), solve.cache_info().currsize, solution]


def run(times, inputs):
    from .saturation import prove

    result = []
    for b, base, n, width, tests in old("fold"):
        trials = [lower(b, h) for h in product(range(2), repeat=2)]
        extra = []
        machine = None
        if b != 128:
            extra = [
                prove(b, {2: 415, 4: 431, 256: 494}[b], h)
                for h in product(range(2), repeat=2)
            ]
            if b != 4:
                machine = reroute(b)
                width = machine["width"]
        bound = max(
            n, min([width, *[max(t[1], u["lower"]) for t, u in zip(trials, extra)]])
        )
        assert bound == width
        result.append([b, n, bound, width, trials, extra, machine])
    return result


def reroute(b):
    from ..twentynine.fold import ok

    groups = initial(b) + [[]]
    ids = {x: i for i, g in enumerate(groups) for x in g}
    spare = len(groups) - 1
    route = [ids[min(g) | b] for g in groups[:-1]] + [spare]
    B = [set() for _ in groups]
    third = [set() for _ in groups]
    mask = list(map(set, groups))
    go = {(i, b): j for i, j in enumerate(route)}
    for x, i in ids.items():
        v = x | b
        j = route[i]
        mask[j].add(v)
        k = route[j]
        B[k].add(v)
        mask[k].add(v)
        third[route[k]].add(v)
        mask[route[k]].add(v)
        mask[route[route[k]]].add(v)

    def accept(g):
        return ok(tuple(sorted(g)))

    def nexts(g, e):
        return {x | e for x in g}

    assert all(not g or accept(g) for g in mask)
    active = list(range(len(groups)))
    fix = [i for i in active if B[i]]

    def options(i, e):
        nxt = nexts(B[i], e)
        now = nexts(third[i], e)

        def check(j):
            if not accept(mask[j] | now | nxt):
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

    dest = spare
    choice = 390
    for e, j in zip(
        [16, 64, 8],
        ([dest, ids[486], ids[choice]] if b == 256 else [ids[407], dest, ids[choice]]),
    ):
        i = ids[391]
        assert j in options(i, e)
        assign(i, e, j)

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
    assert all(not g or accept(g) for g in mask)
    return dict(
        width=len(groups),
        initial=groups,
        reach=list(map(sorted, mask)),
        updates=[[go.get((i, e), i) for e in BITS] for i in range(len(groups))],
        arcs=len(missing),
    )
