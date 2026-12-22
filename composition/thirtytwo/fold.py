"""One static update matrix, even on overlapping prefix and suffix alphabets."""

from functools import cache
from itertools import product

from ..twentyfive.fold import cover, graph
from ..twentynine.fold import BITS, data, ok
from .common import prev


@cache
def initial(x, y, strict=False, *, candidates=False):
    if not x:
        base, last = dispatch()
        cand = set()
        for g in base:
            if len(g) == 1:
                cand.add(tuple(g))
                continue
            seq = {tuple(j for j in g if j | y in t) for t in last}
            cand.update(a for a in seq if a and not any(set(a) < set(b) for b in seq))
        return cover(sorted(cand))[0]
    cand = set()

    @cache
    def add(g):
        if not g:
            return
        if ok(g) and ok(tuple(sorted({v | x for v in g}))):
            cand.add(g)
        else:
            for i in range(len(g)):
                add(g[:i] + g[i + 1 :])

    for q in data()[1]:
        a = tuple(v for v in q if (v & x and v & y))
        for h in [(v,) for v in a] if strict else [a]:
            V = {v ^ t for v in h for t in (0, x, y, x | y)}
            links = {
                i: {j for j in V if i != j and ok((i, j)) and ok((i | x, j | x))}
                for i in V
            }

            def visit(g, P, X):
                if not P and not X:
                    add(tuple(sorted(g)))
                    return
                p = max(sorted(P | X), key=lambda j: len(links[j] & P))
                for i in sorted(P - links[p]):
                    visit(g + [i], P & links[i], X & links[i])
                    P.remove(i)
                    X.add(i)

            visit([], V, set())
    maximal = []
    for t in sorted(cand, key=lambda g: (-len(g), g)):
        if not any(set(t) <= v for v in maximal):
            maximal.append(set(t))
    if candidates:
        return sorted(tuple(sorted(t)) for t in maximal)
    return cover(sorted(tuple(sorted(t)) for t in maximal))[0]


@cache
def dispatch():
    return [graph(data()[0], i)[2] for i in (1, 3)]


def replay(x, y, gs, go):
    ids = {v: j for j, g in enumerate(gs) for v in g}
    report = list(map(set, gs))
    states = {(ids[v], v) for v in range(512)}
    for letters in ([x] if x else BITS, [y], BITS, BITS):
        states = {(go[i][BITS.index(e)], v | e) for i, v in states for e in letters}
        for i, v in states:
            report[i].add(v)
    assert all(ok(tuple(sorted(g))) for g in report)
    return list(map(sorted, report))


def build(x, y):
    # For the two distinct prescribed letters, use private copies for
    # nonliteral intermediate images when no initial destination fits.
    gs = initial(x, y, True) if x else initial(x, y)
    ids = {v: j for j, g in enumerate(gs) for v in g}
    assert all(len({v | x | y for v in g}) == 1 for g in gs)
    route = [[ids[max(g) | e] for e in BITS] for g in gs]
    if x:
        extra = {}
        masks = list(map(set, gs))
        for i, g in enumerate(gs):
            packet = {v | x for v in g}
            if len(packet) > 1:
                z = min(packet) | y
                candidates = {ids[v] for v in packet}
                dest = next(
                    (
                        j
                        for j in sorted(candidates)
                        if ok(tuple(sorted(masks[j] | packet)))
                    ),
                    None,
                )
                if dest is None:
                    if z not in extra:
                        extra[z] = len(route)
                        route.append([ids[z]] * 9)
                        masks.append(set())
                    dest = extra[z]
                route[i][BITS.index(x)] = dest
                masks[dest] |= packet
        gs = gs + [[] for _ in extra]
    report = replay(x, y, gs, route)
    return [x, y, len(gs), gs, route, report]


def run(times, inputs):
    panel = prev("disclosure")["dispatch"]
    literal = [build(0, y) for y in BITS]
    assert all(panel["lower"][y] == k for _, y, k, *_ in literal)
    from ..thirtyone.disclosure import tariffs

    costs = [273] + [panel["lower"][b] if b in BITS else 512 for b in range(1, 512)]
    prices = tariffs(costs)
    fold = []
    for x, y in product(BITS, repeat=2):
        if x == y:
            continue
        row = build(x, y)
        fold.append([x, y, len(initial(x, y)), len(initial(x, y, True)), row[2]])
    return dict(literal=literal, prices=prices, fold=fold)
