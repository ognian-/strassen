"""One redirection after a merged pair of initial arcs."""

from ..fortyfive.fold import BITS, ORDERS, intersections, simulate
from ..fortyfive.fold import run as replay
from .common import past


def hit(H, starts_by_order, bad, cells=None):
    # Every repair must break a concrete bad pair of outputs. Compute
    # a path to each, then try changing each arc on the two paths.
    if cells is None:
        cells = past(24, "dispatch")["cells"]
    from itertools import combinations

    bad_id, V = bad[0]
    pair = next((p for p in combinations(V, 2) if not all(intersections(p, cells))), V)
    paths = {}
    for order, init in zip(ORDERS, starts_by_order):
        Q = {(i, x): () for x, i in enumerate(init)}

        def save(Q):
            for (i, x), w in Q.items():
                if i == bad_id and x in pair:
                    paths.setdefault(x, w)

        for e in order:
            save(Q)
            j = BITS.index(e)
            Q = {(H[i][j], x | e): w + ((i, j),) for (i, x), w in Q.items()}
        todo = list(Q)
        for i, x in todo:
            for j, e in enumerate(BITS):
                y = H[i][j], x | e
                if y not in Q:
                    Q[y] = Q[i, x] + ((i, j),)
                    todo.append(y)
        save(Q)
    assert len(paths) == len(pair)
    # A change of an initial transition is outside this repair model.
    arcs = sorted({e for p in paths.values() for e in p if e[0] < len(H) - 15})
    return arcs, pair


def repair(a, b, choice, H, starts_by_order, bad):
    A, p = hit(H, starts_by_order, bad)
    B, q = hit(H, starts_by_order, bad[::-1])
    log = []
    candidates = set()
    for i, j in sorted(set(A) & set(B)):
        before = H[i][j]
        for u in range(len(H)):
            if u == before:
                continue
            H[i][j] = u
            conflicts = simulate(H, starts_by_order, None)[0]
            assert conflicts
            C, _ = hit(H, starts_by_order, conflicts)
            candidates.update(((i, j), f) for f in C if (i, j) != f)
        H[i][j] = before
    for e, f in sorted(candidates):
        # Reachability without either arc gives mandatory destination
        # observations independent of the two replacement choices.
        cells = past(24, "dispatch")["cells"]
        fixed = [set() for _ in H]
        arrivals = {e: set(), f: set()}
        for order, init in zip(ORDERS, starts_by_order):
            cur = set(zip(init, range(512)))

            def step(i, x, j, *, arrivals=arrivals):
                y = x | BITS[j]
                if (i, j) in arrivals:
                    arrivals[i, j].add(y)
                else:
                    yield H[i][j], y

            for bit in order:
                for i, x in cur:
                    fixed[i].add(x)
                cur = {y for i, x in cur for y in step(i, x, BITS.index(bit))}
            seen = set()
            while cur:
                for i, x in cur:
                    fixed[i].add(x)
                seen |= cur
                cur = {
                    y for i, x in cur for j in range(len(BITS)) for y in step(i, x, j)
                } - seen
        if not all(all(intersections(g, cells)) for g in fixed if g):
            log.append([e, f, None])
            continue

        def targets(arc, *, arrivals=arrivals, cells=cells, fixed=fixed):
            i, j = arc
            return [
                k
                for k, g in enumerate(fixed)
                if k != H[i][j] and all(intersections(g | arrivals[arc], cells))
            ]

        i, j = e
        k, column = f
        x, y = H[i][j], H[k][column]
        U, V = targets(e), targets(f)
        wins = []
        for u in U:
            for v in V:
                H[i][j], H[k][column] = u, v
                if not simulate(H, starts_by_order, None)[0]:
                    wins.append([u, v])
        H[i][j], H[k][column] = x, y
        log.append([e, f, [U, V, wins]])
    return [a, b, choice, A, p, B, q, log]


def run(times, inputs):
    return replay(times, inputs, repair)
