"""Change one shared initializer for both constrained transition orders."""

from ..fortyeight.fold import BITS, ORDERS, intersections, past, replay, simulate


def repair(a, b, choice, H, S, bad):
    assert S[0] == S[1]
    cells = past(24, "dispatch")["cells"]
    # A bad pair can only disappear by redirecting an initializer on
    # one of two paths reaching it. Retain the origin with each state.
    paths = {}
    i, V = bad[0]
    from itertools import combinations

    pair = next((p for p in combinations(V, 2) if not all(intersections(p, cells))), V)
    for order, init in zip(ORDERS, S):
        cur = {(t, x): x for x, t in enumerate(init)}

        def record(cur):
            for (j, x), origin in cur.items():
                if j == i and x in pair:
                    paths.setdefault(x, origin)

        for v in order:
            record(cur)
            cur = {(H[j][BITS.index(v)], x | v): o for (j, x), o in cur.items()}
        Q = list(cur)
        for j, x in Q:
            for k, v in enumerate(BITS):
                y = H[j][k], x | v
                if y not in cur:
                    cur[y] = cur[j, x]
                    Q.append(y)
        record(cur)
    assert len(paths) == len(pair)
    wins = []
    n = 0
    for x in sorted(set(paths.values())):
        for i in range(len(H)):
            if i == S[0][x]:
                continue
            updated = [list(p) for p in S]
            for p in updated:
                p[x] = i
            n += 1
            if not simulate(H, updated, None, cells)[0]:
                wins.append([x, i])
    return [a, b, choice, paths, n, wins]


def run(times, inputs):
    from multiprocessing import Pool

    tasks = []

    def record(*args):
        tasks.append(args)
        return len(tasks) - 1

    result = replay(times, inputs, record)
    with Pool(6) as pool:
        rows = pool.starmap(repair, tasks)
    result["feasible"] = [
        rows[i] if isinstance(i, int) else i for i in result["feasible"]
    ]
    return result
