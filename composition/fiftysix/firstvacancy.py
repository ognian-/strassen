"""Price first replacement of exclusive owners along an ordered transfer."""

from itertools import pairwise

from ..fiftyfour._borrow import Routes
from ..fiftythree.owners import sources
from .gateproof import names
from .latepacking import MARKED, verify


def chains(graph, start, end):
    """Induced paths from the last start vertex to the first target."""

    def visit(path, forbidden):
        x = path[-1]
        if x in end:
            yield path
            return
        for y in sorted(graph[x] - forbidden):
            yield from visit(path + [y], forbidden | graph[x])

    for x in sorted(start):
        yield from visit([x], start)


def independent(C, path, candidates, ordered=True):
    # A first replacement cannot pay for two selected owners. For each
    # consecutive pair of path vertices, retain all masks that might give
    # a free part of the unshortened chain under the first-service order.
    tags = []
    pos = {x: i for i, x in enumerate(path)}
    for m in candidates:
        selected = m & C
        if not selected:
            continue
        if len(selected) > 1:
            return False
        (c,) = selected
        tags.append((m, pos.get(c, -1) if ordered else -1))
    for k, (x, y) in enumerate(pairwise(path)):
        connected = {x}
        while True:
            new = connected.union(*(m for m, r in tags if r <= k and m & connected))
            if new == connected:
                break
            connected = new
        if y in connected:
            return False
    return True


def select(available, path, candidates, ordered):
    pos = {x: i for i, x in enumerate(path)}
    pool = [m for m in candidates if len(m) > 1 and m & available]
    C = set()
    for c in sorted(available, key=lambda x: (-pos.get(x, -1), x)):
        if independent(C | {c}, path, pool, ordered):
            C.add(c)
    return C


def supplies(B):
    verify(B)
    P = [set(names(B.H[x])) for x in B.P]
    U = set(names(B.initial))
    masks = [set(names(m)) for m in set(B.H.values()) if not m & ~B.initial]
    fresh = [set(names(m)) for m in sorted(B.unused) if not m & ~B.initial]
    graph = {x: set().union(*(m for m in masks if x in m)) - {x} for x in U}
    assert [P[i] for i in [81, 82]] == [{130}, {187}]
    assert not graph[130] and not graph[187]
    X = set(MARKED)
    assert all(v <= X for v in P[78:81])
    assert not X & P[59]
    assert [P[h] for h in [79, 80]] == [{80, 87, 170}, {80, 112, 214}]
    for h, c in [(79, 87), (80, 112)]:
        assert c in names(B.own[h])
        assert all(m == {c} for m in fresh if c in m)
    assert P[19] == {114, 208}
    assert all(m <= {69, 114} for m in masks if 114 in m and 208 not in m)
    return P, graph, fresh


def study(B):
    P, graph, fresh = supplies(B)
    rows = []
    for path in chains(graph, P[59], set.union(*P[78:])):
        S = set(path)
        edited = {i for i in range(78) if i != 59 and S & P[i]}
        required = set().union(*(set(names(B.own[i])) for i in edited | {59, 78}))
        # Three more charges are proved independently. One early supplier
        # of 114, one restoration above 78, and either 87 or 112.
        required -= {69, 114, 87, 112}
        scores = []
        witnesses = []
        for ordered in [False, True]:
            C = select(required, path, fresh, ordered)
            assert independent(C, path, fresh, ordered)
            scores.append(2 + len(edited) + len(path) - 1 + len(C) + 3)
            witnesses.append(sorted(C))
        baseline = 2 + 2 * len(edited) + len(path) - 1
        rows.append([path, sorted(edited), baseline, scores, witnesses])
    assert rows
    return {
        "minimum": [
            min(row[2] for row in rows),
            *(min(row[3][i] for row in rows) for i in range(2)),
        ],
        "rows": rows,
    }


def run(times, inputs):
    P, L = sources()
    return [study(Routes(P, F)) for F in L]
