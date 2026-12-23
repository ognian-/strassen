"""One redirection after a merged pair of initial arcs."""

from ..fortyfive.fold import BITS, ORDERS, intersections, simulate
from ..fortyfive.fold import run as replay
from .common import past


def repair(a, b, choice, H, I, bad):
    # Every repair must break a concrete bad pair of outputs. Compute
    # a path to each, then try changing each arc on the two paths.
    cells = past(24, "dispatch")["cells"]
    from itertools import combinations

    bad_id, V = bad[0]
    pair = next((p for p in combinations(V, 2) if not all(intersections(p, cells))), V)
    paths = {}
    for order, init in zip(ORDERS, I):
        Q = {(i, x): () for x, i in enumerate(init)}

        def save():
            for (i, x), w in Q.items():
                if i == bad_id and x in pair:
                    paths.setdefault(x, w)

        for e in order:
            save()
            j = BITS.index(e)
            Q = {(H[i][j], x | e): w + ((i, j),) for (i, x), w in Q.items()}
        todo = list(Q)
        for i, x in todo:
            for j, e in enumerate(BITS):
                y = H[i][j], x | e
                if y not in Q:
                    Q[y] = Q[i, x] + ((i, j),)
                    todo.append(y)
        save()
    assert len(paths) == len(pair)
    # A change of an initial transition is outside this repair model.
    arcs = sorted(set(e for p in paths.values() for e in p if e[0] < len(H) - 15))
    checked = 0
    for i, j in arcs:
        old = H[i][j]
        for x in range(len(H)):
            if x == old:
                continue
            H[i][j] = x
            checked += 1
            if not simulate(H, I, None)[0]:
                return [a, b, choice, pair, arcs, checked, [i, j, x]]
        H[i][j] = old
    return [a, b, choice, pair, arcs, checked, None]


def run(times, inputs):
    return replay(times, inputs, repair)
