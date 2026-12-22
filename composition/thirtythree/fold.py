"""Static packet saturation and common-update quotients."""

from ..thirtytwo.fold import BITS, ok, initial, replay
from .common import get
from itertools import combinations


def attempt(x, y, spare, variant):
    gs = initial(x, y) + [[] for _ in range(spare)]
    ids = {v: j for j, g in enumerate(gs) for v in g}
    L = len(gs)
    seen = [set(g) for g in gs]
    table = {}
    states = {j: set(g) for j, g in enumerate(gs) if g}

    def legal(g):
        return ok(tuple(sorted(g)))

    for k, letters in enumerate(([x], [y], BITS, BITS)):
        packets = {
            (i, b): {v | b for v in g} for i, g in states.items() for b in letters
        }
        nxt = {}
        for edge, p in sorted(
            packets.items(), key=lambda z: (z[0] not in table, -len(z[1]), z[0])
        ):
            if edge in table:
                targets = [table[edge]]
            else:
                direct = sorted({ids[v] for v in p}, reverse=bool(variant))
                targets = direct + [j for j in range(L) if j not in direct]
            for j in targets:
                if legal(seen[j] | p):
                    nxt.setdefault(j, set()).update(p)
                    table[edge] = j
                    seen[j] |= p
                    break
            else:
                return dict(
                    depth=k,
                    edge=edge,
                    packet=sorted(p),
                    fixed=table.get(edge),
                    entries=len(table),
                )
        states = nxt
    go = [[table.get((i, b), 0) for b in BITS] for i in range(L)]
    assert replay(x, y, gs, go) == list(map(sorted, seen))
    return dict(width=L, go=go, groups=gs)


def common(a, b):
    # Greatest bisimulation respecting identical initial literal groups.
    _, x, n, g, A, _ = a
    _, y, m, h, B, _ = b
    names = {tuple(t): i for i, t in enumerate(g)}
    match = {j: names[tuple(t)] for j, t in enumerate(h) if tuple(t) in names}
    start = len(match)
    while True:
        follow = {
            j: i
            for j, i in match.items()
            if all(match.get(v) == u for u, v in zip(A[i], B[j]))
        }
        if follow == match:
            break
        match = follow
    # Unmatched nodes are disjoint. Both arm embeddings commute.
    image = [match.get(j) for j in range(m)]
    size = n
    for j, u in enumerate(image):
        if u is None:
            image[j] = size
            size += 1
    go = A + [[image[v] for v in B[j]] for j in range(m) if j not in match]
    assert all(go[image[j]] == [image[v] for v in B[j]] for j in range(m))
    return [x, y, max(n, m), start, len(match), size, sorted(match.items())]


def run(times, inputs):
    panel = get("fold")
    orders = []
    for a, b in combinations(BITS, 2):
        for x, y in [(a, b), (b, a)]:
            routes = []
            for spare, variant in [(0, 0), (0, 1), (1, 0), (1, 1)]:
                t = attempt(x, y, spare, variant)
                routes.append([spare, variant, t])
                if "width" in t:
                    break
            orders.append([x, y, len(initial(x, y)), routes])
    return dict(
        orders=orders,
        shared=[common(a, b) for a, b in combinations(panel["literal"], 2)],
    )
